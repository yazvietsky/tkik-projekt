from lark import Lark

grammar = """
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
"""

parser = Lark(grammar, start='start', parser='lalr')

kod_zrodlowy = """
函数 f(整数 x, 整数 y) {
    变量 整数 a 是 三 加 foo;
    返回 a;
}
"""

drzewo_ast = parser.parse(kod_zrodlowy)
print(drzewo_ast.pretty())