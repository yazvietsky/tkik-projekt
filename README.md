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
| 结构         | jiégòu  | struct           | Słowo kluczowe definicji struktury                      |
| 的           | de      | . (kropka)       | Operator dostępu do pola struktury |
| 星           | xīng    | * (gwiazdka)     | Deklaracja wskaźnika (整数 星) oraz dereferencja (星 x). |
| 址           | zhǐ     | & (ampersand)    | Operator pobrania adresu pamięci.                        |
| [ ]          | -       | [ ]              | Klasyczne nawiasy dla tablic. |
| 分配         | fēnpèi  | malloc()         | Alokacja pamięci.        |
| 释放         | shìfàng | free()           | Zwalnianie pamięci.                                      |
| 与           | yǔ      | &&               | Logiczne AND.                                            |
| 或           | huò     | ||               | Logiczne OR.                                             |
| 非           | fēi     | !                | Logiczne NOT.                                            |
| 不等于       | bù děngyú | !=             | Operator nierówności.                                    |

Gramatyka SinoC została zaprojektowana tak, aby zachować strukturę zbliżoną do języka C, ale z wykorzystaniem chińskiej symboliki.
EBNF

```
grammar SinoC;

program: (struct_def | function_def | statement)+ ;

// STRUKTURY
struct_def: '结构' CNAME '{' struct_member+ '}' ';' ;
struct_member: type_spec CNAME ('[' expr ']')? ';' ;

type_spec: base_type '星'* ;
base_type: '整数' | '结构' CNAME ;

// FUNKCJE
function_def: '函数' type_spec? (CNAME | '主') '(' params? ')' '{' body '}' ;
params: param (',' param)* ;
param: type_spec CNAME ;

body: statement+ ;

statement: var_decl ';'
         | assignment ';'
         | if_stmt
         | while_stmt
         | print_stmt ';'
         | return_stmt ';'
         | free_stmt ';'
         | expr ';' // Pozwala na samodzielne wywołania funkcji, np. func();
         ;

var_decl: '变量' type_spec CNAME ('[' expr ']')? ('是' expr)? ;

assignment: l_value '是' expr ;

l_value: '星' l_value               // Dereferencja: *x = ...
       | l_value '[' expr ']'       // Indeks tablicy: tab[0] = ...
       | l_value '的' CNAME         // Pole struktury: obj.pole = ...
       | CNAME                      // Zwykła zmienna: x = ...
       ;

if_stmt: '如果' '(' expr ')' '{' body '}' ('否则' '{' body '}')? ;
while_stmt: '当' '(' expr ')' '{' body '}' ;
print_stmt: '打印' '(' expr ')' ;
return_stmt: '返回' expr ;
free_stmt: '释放' '(' expr ')' ; 

// WYRAŻENIA LOGICZNE
expr: logical_or ;

logical_or: logical_and ('或' logical_and)* ;
logical_and: equality ('与' equality)* ;

equality: relational (('等于' | '不等于') relational)* ;
relational: add_expr (('大于' | '小于' | '大于等于' | '小于等于') add_expr)* ;

add_expr: mul_expr (('加' | '减') mul_expr)* ;
mul_expr: unary_expr (('乘' | '除') unary_expr)* ;

// Operatory jednoargumentowe
unary_expr: '非' unary_expr         // !x
          | '址' unary_expr         // &x
          | '星' unary_expr         // *x
          | postfix_expr
          ;

postfix_expr: primary_expr ( '[' expr ']' 
                           | '的' CNAME 
                           )* ;

primary_expr: NUMBER 
            | CNAME 
            | '(' expr ')' 
            | chinese_digit 
            | alloc_expr 
            | func_call 
            ;

func_call: CNAME '(' args? ')' ;
args: expr (',' expr)* ;

// ALOKACJA PAMIĘCI
// Wzorce: 分配(整数) -> malloc(sizeof(int)), 分配(整数, 十) -> malloc(sizeof(int) * 10)
alloc_expr: '分配' '(' base_type (',' expr)? ')' ;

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

// LEKSER
CNAME: [a-zA-Z_][a-zA-Z0-9_]* ;
NUMBER: [0-9]+ ;
WS: [ \t\r\n]+ -> skip ;


%import common.CNAME
%import common.NUMBER
%import common.WS
%ignore WS

```