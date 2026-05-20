grammar Fortran90;

// ==========================================
// PARSER (Fortran Standard Nomenclature)
// ==========================================

executable_program
    : program_unit+ EOF
    ;

program_unit
    : main_program
    | subprogram
    ;

main_program
    : KW_PROGRAM IDENTIFIER terminator
      specification_part?
      execution_part?
      internal_subprogram_part?
      KW_END KW_PROGRAM IDENTIFIER? terminator?
    ;

internal_subprogram_part
    : KW_CONTAINS terminator subprogram*
    ;

subprogram
    : KW_SUBROUTINE IDENTIFIER ( PUNCT_LPAREN dummy_arg_list? PUNCT_RPAREN )? terminator
      specification_part?
      execution_part?
      KW_END KW_SUBROUTINE IDENTIFIER? terminator?
    | type_specifier? KW_FUNCTION IDENTIFIER ( PUNCT_LPAREN dummy_arg_list? PUNCT_RPAREN )? terminator
      specification_part?
      execution_part?
      KW_END KW_FUNCTION IDENTIFIER? terminator?
    ;

dummy_arg_list
    : IDENTIFIER ( PUNCT_COMMA IDENTIFIER )*
    ;

// --- Specification Part (Deklaracje) ---
specification_part
    : implicit_part? declaration_construct+
    ;

implicit_part
    : KW_IMPLICIT KW_NONE terminator
    ;

declaration_construct
    : type_declaration_stmt
    ;

type_declaration_stmt
    : type_specifier ( PUNCT_COMMA attr_spec )* ( PUNCT_DBLCOLON | PUNCT_COMMA )? entity_decl_list terminator
    ;

attr_spec
    : KW_INTENT PUNCT_LPAREN ( KW_IN | KW_OUT | KW_INOUT ) PUNCT_RPAREN
    ;
type_specifier
    : KW_INTEGER
    | KW_REAL
    | KW_LOGICAL
    | KW_CHARACTER
    ;

entity_decl_list
    : entity_decl ( PUNCT_COMMA entity_decl )*
    ;

entity_decl
    : IDENTIFIER ( PUNCT_LPAREN array_spec PUNCT_RPAREN )?
    ;

array_spec
    : expr ( PUNCT_COMMA expr )*
    ;

// --- Execution Part (Instrukcje) ---
execution_part
    : executable_construct+
    ;

executable_construct
    : action_stmt
    | if_construct
    | do_construct
    | terminator // puste linie
    ;

action_stmt
    : assignment_stmt
    | print_stmt
    | read_stmt
    | call_stmt
    | return_stmt
    ;

assignment_stmt
    : variable OP_ASSIGN expr terminator
    ;

print_stmt
    : KW_PRINT OP_MUL ( PUNCT_COMMA output_item_list )? terminator
    ;

read_stmt
    : KW_READ OP_MUL ( PUNCT_COMMA input_item_list )? terminator
    ;

call_stmt
    : KW_CALL IDENTIFIER ( PUNCT_LPAREN actual_arg_list? PUNCT_RPAREN )? terminator
    ;

return_stmt
    : KW_RETURN terminator
    ;

// --- Constructs (Bloki sterujące) ---
if_construct
    : KW_IF PUNCT_LPAREN expr PUNCT_RPAREN KW_THEN terminator
      execution_part?
      ( KW_ELSE terminator execution_part? )?
      KW_END KW_IF terminator
    ;

do_construct
    : KW_DO IDENTIFIER OP_ASSIGN expr PUNCT_COMMA expr ( PUNCT_COMMA expr )? terminator
      execution_part?
      KW_END KW_DO terminator
    ;

// --- Variables and Expressions ---
variable
    : IDENTIFIER ( PUNCT_LPAREN actual_arg_list PUNCT_RPAREN )?
    ;

output_item_list
    : expr ( PUNCT_COMMA expr )*
    ;

input_item_list
    : variable ( PUNCT_COMMA variable )*
    ;

actual_arg_list
    : expr ( PUNCT_COMMA expr )*
    ;

expr
    : level_1_expr ( OP_OR level_1_expr )*
    ;

level_1_expr
    : level_2_expr ( OP_AND level_2_expr )*
    ;

level_2_expr
    : level_3_expr ( OP_REL level_3_expr )?
    ;

level_3_expr
    : level_4_expr ( OP_ADD level_4_expr )*
    ;

level_4_expr
    : primary ( OP_MUL primary )*
    ;

primary
    : OP_NOT primary
    | OP_ADD primary
    | variable
    | type_specifier PUNCT_LPAREN expr PUNCT_RPAREN // <-- DODANE: Rzutowanie np. REAL(index)
    | NUMBER
    | BOOL_CONST
    | STRING_LITERAL
    | PUNCT_LPAREN expr PUNCT_RPAREN
    ;

// ==========================================
// LEXER
// ==========================================

KW_PROGRAM    : P R O G R A M ;
KW_END        : E N D ;
KW_IMPLICIT   : I M P L I C I T ;
KW_NONE       : N O N E ;
KW_INTEGER    : I N T E G E R ;
KW_REAL       : R E A L ;
KW_LOGICAL    : L O G I C A L ;
KW_CHARACTER  : C H A R A C T E R ;
KW_IF         : I F ;
KW_THEN       : T H E N ;
KW_ELSE       : E L S E ;
KW_DO         : D O ;
KW_PRINT      : P R I N T ;
KW_READ       : R E A D ;
KW_CALL       : C A L L ;
KW_RETURN     : R E T U R N ;
KW_SUBROUTINE : S U B R O U T I N E ;
KW_FUNCTION   : F U N C T I O N ;
KW_CONTAINS   : C O N T A I N S ;
KW_INTENT     : I N T E N T ;
KW_IN         : I N ;
KW_OUT        : O U T ;
KW_INOUT      : I N O U T ;

OP_REL    : '==' | '/=' | '<' | '<=' | '>' | '>=' | '.' E Q '.' | '.' N E '.' | '.' L T '.' | '.' L E '.' | '.' G T '.' | '.' G E '.' ;
OP_ADD    : '+' | '-' ;
OP_MUL    : '*' | '/' ;
OP_AND    : '.' A N D '.' ;
OP_OR     : '.' O R '.' ;
OP_NOT    : '.' N O T '.' ;
OP_ASSIGN : '=' ;

PUNCT_COMMA    : ',' ;
PUNCT_LPAREN   : '(' ;
PUNCT_RPAREN   : ')' ;
PUNCT_DBLCOLON : '::' ;

STRING_LITERAL
    : '\'' ( '\'\'' | ~'\'' )* '\''
    | '"' ( '""' | ~'"' )* '"'
    ;

BOOL_CONST
    : '.' T R U E '.'
    | '.' F A L S E '.'
    ;

IDENTIFIER
    : [a-zA-Z_] [a-zA-Z0-9_]*
    ;

NUMBER
    : [0-9]+ ('.' [0-9]+)?
    ;

terminator
    : ( '\r'? '\n' | ';' )+
    ;

COMMENT
    : '!' ~[\r\n]* -> channel(HIDDEN)
    ;

WS
    : [ \t]+ -> channel(HIDDEN)
    ;

// --- Case Insensitive Fragments ---
fragment A:[aA]; fragment B:[bB]; fragment C:[cC];
fragment D:[dD]; fragment E:[eE]; fragment F:[fF];
fragment G:[gG]; fragment H:[hH]; fragment I:[iI];
fragment J:[jJ]; fragment K:[kK]; fragment L:[lL];
fragment M:[mM]; fragment N:[nN]; fragment O:[oO];
fragment P:[pP]; fragment Q:[qQ]; fragment R:[rR];
fragment S:[sS]; fragment T:[tT]; fragment U:[uU];
fragment V:[vV]; fragment W:[wW]; fragment X:[xX];
fragment Y:[yY]; fragment Z:[zZ];