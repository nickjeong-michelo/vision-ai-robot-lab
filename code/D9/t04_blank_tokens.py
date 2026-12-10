"""D9 t04 — 코드에 남은 빈칸만 센다. 주석과 문자열 속 밑줄 4개는 빈칸이 아니다.

실행: python t04_blank_tokens.py
"""

import io
import tokenize

BLANK = "_" * 4
SRC = f'# TODO(빈칸): {BLANK}를 채운다\nmsg = "빈칸 {BLANK}가 남았습니다"\nGRIP_AT = {BLANK}\n'
print(SRC)

# 토큰은 코드를 낱말 단위로 쪼갠 조각이다. 주석은 COMMENT, 문자열은 STRING 토큰이다. 코드에 쓴 이름은 NAME 토큰이다.
# TODO(빈칸): 토큰 종류가 이름인 것만 고른다. 이름 종류를 나타내는 상수는 `tokenize` 모듈 안에 있다(`dir(tokenize)`로 목록을 본다). 모듈 이름 `tokenize.`를 앞에 붙여 쓴다.
names = [t.string for t in tokenize.generate_tokens(io.StringIO(SRC).readline) if t.type == ____]
print("글자로 찾은 빈칸:", SRC.count(BLANK))
print("코드에 남은 빈칸:", names.count(BLANK))
