# Projekt: SinoC - Kompilator języka opartego na znakach chińskich do C

## Autorzy:
    Mateusz Jaźwiecki
    Mateusz Kalandyk
    Piotr kędziora

## Adresy e-mail:
    mjazwiecki@student.agh.edu.pl
    mkalandyk@student.agh.edu.pl
    pkedziora@student.agh.edu.pl

## Założenia programu
### Opis programu

SinoC to eksperymentalny język programowania, który zastępuje tradycyjne łacińskie słowa kluczowe i identyfikatory znakami chińskiego pisma uproszczonego (Hánzì). Główną ideą projektu jest zbadanie możliwości mapowania pojęć wysokopoziomowych w językach ideograficznych na strukturę imperatywną języka C. Program pozwala na pisanie logiki biznesowej przy użyciu znaków takich jak 如果 (jeśli) czy 循环 (pętla), co czyni kod źródłowy unikalnym wizualnie i koncepcyjnie.
### Cele programu

-  Stworzenie w pełni funkcjonalnego translatora ze znaków chińskich na kod źródłowy C99.
- Implementacja prostego, ale silnego systemu typów (opartego na typach bazowych C).
- Zapewnienie czytelnego mapowania 1-do-1 między konstrukcjami chińskimi a blokami AST (Abstract Syntax Tree).

- Obsługa podstawowych struktur sterujących, deklaracji zmiennych oraz funkcji wejścia/wyjścia.

### Rodzaj translatora

SinoC jest kompilatorem źródło-do-źródła (transpilatorem). Tłumaczy on kod zapisany w formacie .sino na standardowy plik .c.
Planowany wynik działania

Wynikiem działania programu jest plik tekstowy z rozszerzeniem .c, który jest w pełni zgodny ze standardem ISO C99 i może zostać skompilowany do pliku wykonywalnego za pomocą kompilatora GCC lub Clang.
Język implementacji

Kompilator zostanie zaimplementowany w języku Python 3.10+.
Sposób realizacji skanera i parsera

Analiza leksykalna i składniowa zostanie zrealizowana przy pomocy biblioteki Lark. Wykorzystamy algorytm LALR(1), który jest szybki i efektywny dla gramatyk o stałej strukturze. Parser będzie operował bezpośrednio na znakach Unicode, co pozwala na naturalną obsługę chińskich tokenów bez konieczności ich wstępnej transliteracji.
Opis tokenów

Poniższa tabela przedstawia mapowanie kluczowych elementów języka SinoC na ich odpowiedniki w języku C:
| Token     | Znak Chiński        | Opis / Odpowiednik w C            |
|-----------|--------------------|----------------------------------|
| INT_TYPE  | 整数 (zhěngshù)     | Typ całkowity (int)              |
| VAR       | 变量 (biànliàng)    | Słowo kluczowe deklaracji zmiennej |
| IF        | 如果 (rúguǒ)        | Instrukcja warunkowa (if)        |
| ELSE      | 否则 (fǒuzé)        | Blok alternatywny (else)         |
| WHILE     | 当 (dāng)           | Pętla (while)                    |
| PRINT     | 打印 (dǎyìn)        | Funkcja wyjścia (printf)         |
| RETURN    | 返回 (fǎnhuí)       | Zwrócenie wartości (return)      |
| FUNC      | 函数 (hánshù)       | Definicja funkcji                |
| MAIN      | 主 (zhǔ)            | Główna funkcja programu (main)   |
| ZERO      | 零 (líng)           | Cyfra 0                          |
| ONE       | 一 (yī)             | Cyfra 1                          |
| TWO       | 二 (èr)             | Cyfra 2                          |
| PLUS      | 加 (jiā)            | Operator dodawania +             |
| MINUS     | 减 (jiǎn)           | Operator odejmowania -           |
| ASSIGN    | 是 (shì)            | Operator przypisania =           |

Gramatyka SinoC została zaprojektowana tak, aby zachować strukturę zbliżoną do języka C, ale z wykorzystaniem chińskiej symboliki.
EBNF

```
start: program

program: (function_def | statement)+

function_def: "函数" [type] (CNAME | "主") "(" [params] ")" "{" body "}"
params: param ("," param)*
param: type CNAME

body: statement+

statement: var_decl ";"
         | assignment ";"
         | if_stmt
         | while_stmt
         | print_stmt ";"
         | return_stmt ";"

var_decl: "变量" type CNAME ["是" expr]
assignment: CNAME "是" expr
if_stmt: "如果" "(" condition ")" "{" body "}" ["否则" "{" body "}"]
while_stmt: "当" "(" condition ")" "{" body "}"
print_stmt: "打印" "(" expr ")"
return_stmt: "返回" expr

condition: expr comparison_op expr
comparison_op: "等于" | "大于" | "小于"

expr: term (add_op term)*
term: factor (mul_op factor)*
factor: NUMBER | CNAME | "(" expr ")" | chinese_digit

!type: "整数" -> int_type

add_op: "加" | "减"
mul_op: "乘" | "除"

chinese_digit: "零" -> d0
             | "一" -> d1
             | "二" -> d2
             | "三" -> d3
             | "四" -> d4
             | "五" -> d5
             | "六" -> d6
             | "七" -> d7
             | "八" -> d8
             | "九" -> d9
             | "十" -> d10
%import common.CNAME
%import common.NUMBER
%import common.WS
%ignore WS

```
