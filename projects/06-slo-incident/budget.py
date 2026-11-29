"""Request-based SLO arithmetic using a fractional target (0.999 = 99.9%)."""
import argparse
from decimal import Decimal
import json


def calculate(total, bad, target):
    target = Decimal(str(target))
    if total <= 0 or not 0 <= bad <= total or not Decimal(0) < target < Decimal(1):
        raise ValueError('require total > 0, 0 <= bad <= total, and 0 < target < 1')
    allowed = Decimal(total) * (1 - target)
    return {'eligible': total, 'bad': bad, 'target': float(target),
            'observed_sli': float(1 - Decimal(bad) / total),
            'allowed_bad_events': float(allowed),
            'remaining_bad_events': float(allowed - bad),
            'budget_consumed_percent': float(100 * Decimal(bad) / allowed),
            'burn_rate': float((Decimal(bad) / total) / (1 - target))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--total', type=int, required=True)
    p.add_argument('--bad', type=int, required=True)
    p.add_argument('--target', default='0.999')
    a = p.parse_args()
    try:
        print(json.dumps(calculate(a.total, a.bad, a.target), indent=2))
    except (ValueError, ArithmeticError) as error:
        p.error(str(error))


if __name__ == '__main__':
    main()
