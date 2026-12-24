"""Recompute a verified minimum-rate target. No files or network."""
from decimal import Decimal, ROUND_CEILING
import argparse

def bounds(target,total,tested,passed):
    rate=Decimal(str(target))
    if not rate.is_finite() or not 0<rate<=100 or rate.as_tuple().exponent < -12:
        raise ValueError()
    if not all(type(x) is int for x in (total,tested,passed)) or not (0<=passed<=tested<=total<=100000000 and total):
        raise ValueError()
    need=int((rate*total/100).to_integral_value(rounding=ROUND_CEILING))
    upper=passed+total-tested
    return need,upper,'met' if passed>=need else 'short' if upper<need else 'unknown'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='已核定的最低比例目标。必须使用原约定范围。')
    parser.add_argument('percent')
    for field in ('total','tested','passed'):parser.add_argument(field,type=int)
    a=parser.parse_args()
    try:
        need,upper,status=bounds(a.percent,a.total,a.tested,a.passed)
    except (ValueError,ArithmeticError):
        parser.error('请核对目标百分数、全体数、已测数、通过数。分母必须大于零。')
    print(f'至少需要 {need}，可能通过 {a.passed} 至 {upper}，约 {a.passed/a.total:.1%} 至 {upper/a.total:.1%}。'+dict(met='达标',short='未达标',unknown='待核')[status])
