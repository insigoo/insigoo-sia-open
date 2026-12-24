"""Local document reader. No macros, formulas, external relationships or OCR."""
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET
from verified_report import FieldError

def require(test,message):
    if not test:raise FieldError(message)

def xml(z,name):
    raw=z.read(name)
    require(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper() and b'\0' not in raw,"不支持此 XML 编码或外部声明。")
    return ET.fromstring(raw)

def office(path):
    with zipfile.ZipFile(path) as z:
        require(len(z.infolist())<=2500 and sum(f.file_size for f in z.infolist())<=48000000,"文档解压后过大。")
        require(len(set(z.namelist()))==len(z.infolist()) and not any(n.lower().endswith('vbaproject.bin') for n in z.namelist()),"不接受宏或重复条目。")
        if path.suffix.lower()=='.docx':
            w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            root=xml(z,'word/document.xml')
            require(not any(root.find('.//'+w+x) is not None for x in ('del','ins','moveFrom','moveTo','altChunk','vanish','txbxContent')),"Word 含修订、隐藏文字或嵌入内容，请先确认正文版本。")
            for i,p in enumerate(root.iter(w+'p'),1):
                value=''.join(n.text or '' for n in p.iter(w+'t')).strip()
                if value:yield f'正文第{i}段',value
            return
        ss=[]
        def rich(el):
            return ''.join(t.text or '' for t in el.findall('{*}t')+el.findall('{*}r/{*}t'))
        if 'xl/sharedStrings.xml' in z.namelist():
            ss=[rich(el) for el in xml(z,'xl/sharedStrings.xml')]
        book=xml(z,'xl/workbook.xml')
        rels={r.get('Id'):r.get('Target') for r in xml(z,'xl/_rels/workbook.xml.rels') if r.get('TargetMode')!='External'}
        for i,sheet in enumerate(book.findall('{*}sheets/{*}sheet'),1):
            require(sheet.get('state','visible')=='visible',"发现隐藏工作表，请先确认可用范围。")
            rid=sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            target=rels[rid]
            key=target[1:] if target.startswith('/') else 'xl/'+target
            require(re.fullmatch(r'xl/worksheets/[\w.-]+\.xml',key),"不支持此工作表类型。")
            root=xml(z,key)
            require(not any(c.get('hidden') in ('1','true') for c in root.findall('.//{*}col')+root.findall('.//{*}row')),"工作表含隐藏行列，请先核实范围。")
            require(not root.findall('.//{*}mergeCell'),"合并单元格可能错配，请使用平铺表。")
            headers={}
            for j,row in enumerate(root.findall('{*}sheetData/{*}row')):
                for cell in row.findall('{*}c'):
                    ref=cell.get('r','')
                    require(re.fullmatch('[A-Z]{1,3}[1-9][0-9]{0,6}',ref),'单元格坐标不完整。')
                    loc=f'工作表{i} {ref}'
                    typ=cell.get('t','n')
                    require(cell.find('{*}f') is None and typ in ('n','s','str','inlineStr'),loc+' 含公式或特殊值，请核对并转成静态值。')
                    raw=cell.findtext('{*}v','')
                    if typ=='inlineStr':raw=rich(cell.find('{*}is'))
                    if typ=='s':
                        require(raw.isdigit(),'共享字符串索引无效。')
                        raw=ss[int(raw)]
                    if not raw.strip():continue
                    col=re.match('[A-Z]+',ref)[0]
                    if j==0:headers[col]=raw.strip()
                    if typ=='n':
                        require(cell.get('s','0')=='0' and re.fullmatch(r'[0-9]+',raw),loc+' 的日期、小数或自定义显示格式需要核对，请转成带单位文本。')
                        unit=re.fullmatch(r'([^()（）]+)[(（](人次|人|个|场|件|条|家|台|站|户|所|次)[)）]',headers.get(col,''))
                        require(unit,loc+' 数值缺少明确单位，请使用“已测（人）”一类表头或带单位的文字。')
                        raw=unit[1]+raw+unit[2]
                        loc+='（按表头补单位）'
                    yield loc,raw.strip()

def pages(path):
    try:from pypdf import PdfReader
    except ImportError:raise FieldError("本机 Python 缺少 pypdf，无法核算 PDF。勿自动安装依赖，可提供 UTF-8 文字版。")
    reader=PdfReader(str(path))
    require(not reader.is_encrypted and 0<len(reader.pages)<=100,"PDF 加密、无页或超过100页。")
    for i,page in enumerate(reader.pages,1):
        text=page.extract_text().strip()
        require(text and '\ufffd' not in text and '\x00' not in text,f"PDF 第{i}页缺少可用文字，请核对扫描件或字符编码。")
        yield f'第{i}页',text

def extract(path):
    ext=path.suffix.lower()
    require(path.is_file() and path.stat().st_size<=10000000,'单个文档须在10 MB以内。')
    try:
        if ext in ('.docx','.xlsx'):chunks=office(path)
        elif ext=='.pdf':chunks=pages(path)
        elif ext in ('.txt','.csv','.md'):chunks=[('原文',path.read_text('utf-8-sig'))]
        else:raise FieldError("仅支持 DOCX、XLSX、文字 PDF、TXT、MD、CSV。")
        lines=[];locations=[];size=0
        for loc,line in chunks:
            locations.append((size+1,loc))
            size+=len(line)+1
            require(size<=300000 and len(lines)<20000,'文档过长，请分期处理。')
            lines.append(line)
        text='\n'.join(lines)
        require(text.strip(),'未提取到正文。')
        return text,locations
    except FieldError:raise
    except Exception:raise FieldError('无法解析文档，请检查格式、文件完整性及加密状态。') from None

def sources(folder,names):
    require(type(names) is list and 1<=len(names)<=8,'一次仅处理一至八份同一期材料。')
    result=[];seen=set()
    for name in names:
        require(type(name) is str and name and not any(c in name for c in '/\\:\x00') and name.strip()==name,'只接受当前目录文件名。')
        path=folder/name
        require(not path.is_symlink() and path.resolve().parent==folder.resolve() and path not in seen,'拒绝链接、重复或目录外文件。')
        seen.add(path)
        result.append(extract(path))
    return result
