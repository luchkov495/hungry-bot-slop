#!/usr/bin/env python3
"""Conservative Russian editorial linter (hints only, not AI detection).

Usage: python scripts/ru_slop_lint.py [path|-] [--json] [--genre generic|legal|academic|creative]
Outputs matches with snippet and editorial reasons; NEVER asserts AI authorship.
"""
import argparse
import json
import re
import sys
from dataclasses import dataclass

@dataclass(frozen=True)
class Rule:
    code: str
    phrase: str
    expression: str
    why: str
    genre_exception: tuple[str, ...] = ()

RULES = [
 Rule('T01', 'пустое вступление',r'\bв\s+(?:современном\s+мире|условиях\s+стремительн\w+\s+развития)\b','Проверь, не откладывает ли формула главную мысль'),
 Rule('T02', 'маркер важности',r'\b(?:важно|следует)\s+(?:отметить|подчеркнуть)\b','Начни с содержательного тезиса'),
 Rule('T04', 'пустая оценка',r'\b(?:на\s+нов\w+\s+уров\w+|качественно\s+нов\w+\s+уров\w+)','Назови конкретное изменение'),
 Rule('T07', 'риторическое противопоставление',r'\b(?:не\s+просто|не\s+только)\b.{0,90}\b(?:а|но)\s+(?:настоящ\w+|цел\w+|способ|нов\w+)\b','Проверь, есть ли реальное противопоставление'),
 Rule('T19', 'расплывчатое определение',r'\bкомплексн\w+\s+решени\w*\b','Назови состав или результат решения'),
 Rule('T20', 'маркетинговый штамп',r'\bбесшовн\w+\s+(?:экосистем\w*|интеграци\w*)','Проверь, указано ли конкретное взаимодействие систем'),
 Rule('T21', 'канцелярит',r'\bосуществля\w+\s+(?:реализаци\w*|выполнени\w*|проведени\w*)','Замени на точный глагол действия'),
 Rule('R31', 'номинализация',r'\b(?:осуществлени\w*|обеспечени\w*)\s+(?:процесс\w*|мероприяти\w*)\b','Найди действующее лицо и конкретное действие',('legal','academic')),
 Rule('R32', 'пассив без исполнителя',r'\b(?:был[аои]?\s+проведен\w*|был[аои]?\s+осуществлен\w*)\s+(?:работ\w*|мероприяти\w*|анализ\w*)\b','Уточни исполнителя, если это необходимо по смыслу',('legal','academic')),
 Rule('R33', 'абстрактная отсылка',r'\bданн\w+\s+(?:решени\w*|сервис\w*|систем\w*|инструмент\w*)\b','Употреби название предмета, если так понятнее',('legal',)),
 Rule('R34', 'избыточная временная формула',r'\bна\s+сегодняшн\w+\s+ден\w*\b','Можно ли написать «сейчас» или точную дату?'),
 Rule('R35', 'безличное существование',r'\b(?:имеет\s+место|присутствует)\s+(?:снижени\w*|увеличени\w*|тенденци\w*)','Назови наблюдаемый показатель'),
 Rule('R36', 'универсальная польза',r'\bпозволя\w+\s+(?:значительно\s+)?(?:повысить\s+эффективност\w*|улучшить\s+качество)\b','Уточни механизм и проверенную выгоду'),
 Rule('R37', 'универсальное обещание',r'\bобеспечива\w+\s+(?:качественн\w+\s+взаимодействи\w*|высок\w+\s+уров\w*)\b','Назови действие или доказательство'),
 Rule('R38', 'пустая связка',r'\bпредставля\w+\s+собой\s+(?:эффективн\w+|инновационн\w+|современн\w+)\b','Назови конкретный предмет или функцию'),
 Rule('R39', 'лишняя рамка',r'\bв\s+рамках\s+(?:реализаци\w*|выполнени\w*|осуществлени\w*|проведени\w*)\b','Убери рамку, если она не добавляет смысла',('legal','academic')),
 Rule('R41', 'риторический анонс',r'\bотдельно\s+стоит\s+отметить\b','Покажи сам важный факт без предварительного анонса'),
 Rule('R42', 'запретное отрицание',r'\bнельзя\s+не\s+отметить\b','Назови мысль прямо'),
 Rule('R44', 'лишняя связка',r'\bв\s+свою\s+очередь\b','Проверь, есть ли реальная последовательность'),
 Rule('R47', 'безымянный авторитет',r'\b(?:как\s+известно|эксперты\s+(?:сходятся\s+во\s+мнении|отмечают))\b','Укажи источник или убери недоказанную ссылку на авторитет'),
]

def check(text: str, genre: str = 'generic') -> list[dict]:
  results=[]
  for rule in RULES:
    if genre in rule.genre_exception:
      continue
    for m in re.finditer(rule.expression,text, flags=re.I|re.U):
      results.append({'code':rule.code,'fragment':m.group(0),'start':m.start(),'end':m.end(),
                      'why':rule.why,'caveat':'Редакторская подсказка, не признак авторства ИИ'})
  return sorted(results,key=lambda x:(x['start'],x['end']))

def main(argv=None):
  p=argparse.ArgumentParser(description=__doc__)
  p.add_argument('path', nargs='?',default='-')
  p.add_argument('--genre',choices=['generic','legal','academic','creative'],default='generic')
  p.add_argument('--json',action='store_true')
  args=p.parse_args(argv)
  if args.path=='-': text=sys.stdin.read()
  else:
    with open(args.path,encoding='utf8') as f: text=f.read()
  hits=check(text,args.genre)
  if args.json:
    print(json.dumps({'genre':args.genre,'hits':hits,'is_ai_detection':False},ensure_ascii=False,indent=2))
  elif not hits: print('Совпадений с осторожными словарными эвристиками не найдено. Это не означает, что текст хороший или написан человеком.')
  else:
    for h in hits: print(f"{h['code']}: «{h['fragment']}» ({h['start']}–{h['end']}). {h['why']}")
    print('Совпадения — поводы проверить текст в контексте; не доказательство ИИ-авторства.')
  return 0

if __name__=='__main__':sys.exit(main())
