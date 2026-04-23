from lark import Lark

grammar = """
start: program

program: (struct_def | function_def | statement)+

// STRUKTURY
struct_def: "结构" CNAME "{" struct_member+ "}" ";"
struct_member: type_spec CNAME ["[" expr "]"] ";"

type_spec: base_type "星"*
base_type: "整数" | "结构" CNAME

// FUNKCJE
function_def: "函数" [type_spec] (CNAME | "主") "(" [params] ")" "{" body "}"
params: param ("," param)*
param: type_spec CNAME

body: statement+

statement: var_decl ";"
         | assignment ";"
         | if_stmt
         | while_stmt
         | print_stmt ";"
         | return_stmt ";"
         | free_stmt ";"
         | expr ";"

var_decl: "变量" type_spec CNAME ["[" expr "]"] ["是" expr]

assignment: unary_expr "是" expr

if_stmt: "如果" "(" expr ")" "{" body "}" ["否则" "{" body "}"]
while_stmt: "当" "(" expr ")" "{" body "}"
print_stmt: "打印" "(" expr ")"
return_stmt: "返回" expr
free_stmt: "释放" "(" expr ")"

// WYRAŻENIA LOGICZNE i MATEMATYCZNE
expr: logical_or

logical_or: logical_and ("或" logical_and)*
logical_and: equality ("与" equality)*

equality: relational (("等于" | "不等于") relational)*
relational: add_expr (("大于" | "小于" | "大于等于" | "小于等于") add_expr)*

add_expr: mul_expr (("加" | "减") mul_expr)*
mul_expr: unary_expr (("乘" | "除") unary_expr)*

unary_expr: "非" unary_expr         
          | "址" unary_expr         
          | "星" unary_expr         
          | postfix_expr

postfix_expr: primary_expr ( "[" expr "]" | "的" CNAME )*

primary_expr: NUMBER 
            | CNAME 
            | "(" expr ")" 
            | chinese_digit 
            | alloc_expr 
            | func_call 

func_call: CNAME "(" [args] ")"
args: expr ("," expr)*

// ALOKACJA PAMIĘCI
alloc_expr: "分配" "(" base_type ["," expr] ")"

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
结构 Punkt {
    整数 x;
    整数 y;
};

函数 整数 kwadrat(整数 a) {
    返回 a 乘 a;
}

函数 整数 主() {
    变量 整数 wynik 是 十 加 五 乘 二;

    变量 结构 Punkt 星 wsk 是 分配(结构 Punkt);
    wsk 的 x 是 零;
    wsk 的 y 是 五;

    变量 整数 tab[三];
    变量 整数 i 是 零;

    当 (i 小于 三) {
        tab[i] 是 kwadrat(i);
        打印(tab[i]);
        i 是 i 加 一;
    }

    如果 (wynik 大于 十 与 零 等于 零) {
        打印(wynik);
    } 否则 {
        打印(一);
    }

    变量 整数 星 ptr 是 分配(整数);
    星 ptr 是 九;
    打印(星 ptr);
    
    释放(ptr);
    释放(wsk);

    返回 零;
}
"""

drzewo_ast = parser.parse(kod_zrodlowy)
print(drzewo_ast.pretty())