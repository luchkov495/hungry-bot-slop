#!/usr/bin/env python3
"""Small local regression sample; not a measured empirical accuracy test."""
import importlib.util
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'scripts'/'ru_slop_lint.py'
spec=importlib.util.spec_from_file_location('ru_slop_lint',p)
module=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=module
spec.loader.exec_module(module)

bad='В современном мире наша компания осуществляет реализацию комплексного решения. Отдельно стоит отметить, что оно позволяет повысить эффективность.'
hits=module.check(bad)
codes={i['code'] for i in hits}
assert {'T01','T19','T21','R41','R36'}.issubset(codes),codes
normal='Я подготовил структуру страницы. В ноябре планируем завершить верстку.'
assert module.check(normal)==[]
legal='В рамках реализации договора данное решение является частью соглашения.'
assert not any(h['code'] in {'R33','R39'} for h in module.check(legal,'legal'))
meaningful='Это не просто счетчик, а подтвержденный контроль расхода.'
assert not any(h['code']=='T07' for h in module.check(meaningful))
assert len(module.RULES)>=18
print('PASS: RU lint catches cautious examples, preserves clear Russian, legal exception, meaningful contrast')
