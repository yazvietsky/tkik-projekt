import sys
from antlr4 import FileStream, CommonTokenStream

from generated.Fortran90Lexer import Fortran90Lexer
from generated.Fortran90Parser import Fortran90Parser
from generated.Fortran90Visitor import Fortran90Visitor

from error_handler import CustomErrorListener, CompilerException, SemanticError
from symbol_table import SymbolTable, Symbol

class ASTBuilder:
    """Odpowiada za wczytanie kodu źródłowego i przekształcenie go w drzewo składniowe."""
    def __init__(self, file_path: str):
        self.file_path = file_path

    def build(self):
        input_stream = FileStream(self.file_path, encoding='utf-8')
        
        lexer = Fortran90Lexer(input_stream)
        lexer.removeErrorListeners()
        lexer.addErrorListener(CustomErrorListener())

        stream = CommonTokenStream(lexer)
        
        parser = Fortran90Parser(stream)
        parser.removeErrorListeners()
        parser.addErrorListener(CustomErrorListener())
        
        tree = parser.executable_program()
        return tree, stream


class CodeGeneratorVisitor(Fortran90Visitor):
    """Główny silnik tłumaczący Fortran 90 na C."""
    def __init__(self, token_stream):
        self.token_stream = token_stream
        self.indent_level = 0
        self.symbol_table = SymbolTable()
        self.current_function = None  
        
    def get_indent(self):
        """Zwraca odpowiednią liczbę spacji formatujących kod C."""
        return "    " * self.indent_level

    
    
    
    def visitExecutable_program(self, ctx: Fortran90Parser.Executable_programContext):
        c_code = "#include <stdio.h>\n"
        c_code += "#include <stdlib.h>\n"
        c_code += "#include <stdbool.h>\n"
        c_code += "#include <string.h>\n\n"
        
        
        def find_subprograms(node):
            subs = []
            if isinstance(node, Fortran90Parser.SubprogramContext):
                subs.append(node)
            if hasattr(node, 'children') and node.children:
                for child in node.children:
                    subs.extend(find_subprograms(child))
            return subs
            
        all_subs = find_subprograms(ctx)
        for sub in all_subs:
            c_code += self.visit(sub)
                
        
        
        for child in ctx.children:
            if isinstance(child, Fortran90Parser.Program_unitContext) and child.main_program():
                c_code += self.visit(child.main_program())
                
        return c_code
    
    
    

    def visitSpecification_part(self, ctx: Fortran90Parser.Specification_partContext):
        c_code = ""
        
        for child in ctx.children:
            c_code += self.visit(child)
        return c_code

    def visitImplicit_part(self, ctx: Fortran90Parser.Implicit_partContext):
        
        
        return self.get_indent() + "/* IMPLICIT NONE */\n"

    def visitType_declaration_stmt(self, ctx: Fortran90Parser.Type_declaration_stmtContext):
        c_type, fortran_type = self.visit(ctx.type_specifier())
        entities = self.visit(ctx.entity_decl_list())
        declarations = []
        
        for entity in entities:
            var_name = entity['name']
            is_array = entity['is_array']
            dimensions = entity['dimensions']
            
            
            if self.current_function and var_name.lower() == self.current_function.name.lower():
                
                self.current_function.type_name = fortran_type
                continue 
            
            
            symbol = Symbol(
                name=var_name, 
                type_name=fortran_type, 
                is_array=is_array, 
                dimensions=dimensions
            )
            
            self.symbol_table.define(symbol, line=ctx.start.line)
            
            if hasattr(self, 'current_dummy_args') and var_name in self.current_dummy_args:
                continue
                
            if is_array:
                dims_str = "".join([f"[{dim} + 1]" for dim in dimensions])
                declarations.append(f"{var_name}{dims_str}")
            else:
                declarations.append(var_name)
                
        if declarations:
            return self.get_indent() + f"{c_type} " + ", ".join(declarations) + ";\n"
        return ""

    def visitType_specifier(self, ctx: Fortran90Parser.Type_specifierContext):
        """Mapuje typy z Fortrana 90 na język C, zwraca krotkę: (typ_C, typ_Fortran)"""
        if ctx.KW_INTEGER(): return "int", "INTEGER"
        if ctx.KW_REAL(): return "float", "REAL"
        if ctx.KW_LOGICAL(): return "bool", "LOGICAL"
        if ctx.KW_CHARACTER(): return "char", "CHARACTER"

    def visitEntity_decl_list(self, ctx: Fortran90Parser.Entity_decl_listContext):
        """Zbiera w listę wszystkie deklaracje z jednej linii."""
        entities = []
        for child in ctx.children:
            if isinstance(child, Fortran90Parser.Entity_declContext):
                entities.append(self.visit(child))
        return entities

    def visitEntity_decl(self, ctx: Fortran90Parser.Entity_declContext):
        """Analizuje pojedynczą zmienną (i jej opcjonalne wymiary tablicowe)."""
        var_name = ctx.IDENTIFIER().getText()
        is_array = False
        dimensions = []
        
        
        if ctx.array_spec():
            is_array = True
            dimensions = self.visit(ctx.array_spec())
            
        return {'name': var_name, 'is_array': is_array, 'dimensions': dimensions}

    def visitArray_spec(self, ctx: Fortran90Parser.Array_specContext):
        """Zwraca listę wymiarów tablicy (np. '10' dla arr(10))."""
        dimensions = []
        for expr_ctx in ctx.expr():
            
            dimensions.append(expr_ctx.getText())
        return dimensions
    
    
    

    def visitExecution_part(self, ctx: Fortran90Parser.Execution_partContext):
        c_code = ""
        for child in ctx.children:
            result = self.visit(child)
            if result:
                c_code += result
        return c_code

    def visitExecutable_construct(self, ctx: Fortran90Parser.Executable_constructContext):
        if ctx.terminator():
            return "" 
        return self.visit(ctx.getChild(0))

    def visitAction_stmt(self, ctx: Fortran90Parser.Action_stmtContext):
        return self.visit(ctx.getChild(0))

    

    def visitAssignment_stmt(self, ctx: Fortran90Parser.Assignment_stmtContext):
        var_ctx = ctx.variable()
        var_name = var_ctx.IDENTIFIER().getText()
        
        
        symbol = self.symbol_table.resolve(var_name, line=ctx.start.line)
        
        
        expr_code = self.visit(ctx.expr())
        var_code = self.visit(var_ctx)
        
        
        
        
        if self.current_function and var_name.lower() == self.current_function.name.lower():
            return self.get_indent() + f"return {expr_code};\n"
            
        return self.get_indent() + f"{var_code} = {expr_code};\n"

    def visitVariable(self, ctx: Fortran90Parser.VariableContext):
        var_name = ctx.IDENTIFIER().getText()
        if ctx.actual_arg_list():
            args = self.visit(ctx.actual_arg_list())
            
            
            try:
                
                symbol = self.symbol_table.resolve(var_name)
                if symbol.is_function:
                    
                    return f"{var_name}({', '.join(args)})"
            except SemanticError:
                pass 
                
            
            dims = "][".join(args)
            return f"{var_name}[{dims}]"
            
        return var_name

    

    def visitIf_construct(self, ctx: Fortran90Parser.If_constructContext):
        expr_code = self.visit(ctx.expr())
        c_code = self.get_indent() + f"if ({expr_code}) {{\n"
        
        self.indent_level += 1
        exec_parts = ctx.execution_part()
        
        
        if len(exec_parts) > 0:
            c_code += self.visit(exec_parts[0])
            
        self.indent_level -= 1
        c_code += self.get_indent() + "}\n"
        
        
        if ctx.KW_ELSE():
            
            c_code = c_code.rstrip("\n") + " else {\n"
            self.indent_level += 1
            if len(exec_parts) > 1:
                c_code += self.visit(exec_parts[1])
            self.indent_level -= 1
            c_code += self.get_indent() + "}\n"
            
        return c_code

    def visitDo_construct(self, ctx: Fortran90Parser.Do_constructContext):
        var_name = ctx.IDENTIFIER().getText()
        
        
        self.symbol_table.resolve(var_name, line=ctx.start.line)
        
        
        start_expr = self.visit(ctx.expr(0))
        stop_expr = self.visit(ctx.expr(1))
        step_expr = self.visit(ctx.expr(2)) if len(ctx.expr()) > 2 else "1"
        
        c_code = self.get_indent() + f"for ({var_name} = {start_expr}; {var_name} <= {stop_expr}; {var_name} += {step_expr}) {{\n"
        
        self.indent_level += 1
        if ctx.execution_part():
            c_code += self.visit(ctx.execution_part())
        self.indent_level -= 1
        
        c_code += self.get_indent() + "}\n"
        return c_code

    def _get_format_mask(self, fortran_type: str) -> str:
        """Metoda pomocnicza dobierająca maskę formatującą dla C."""
        masks = {"INTEGER": "%d", "REAL": "%f", "LOGICAL": "%d", "CHARACTER": "%s"}
        return masks.get(fortran_type, "%d")

    def visitPrint_stmt(self, ctx: Fortran90Parser.Print_stmtContext):
        if not ctx.output_item_list():
            return self.get_indent() + 'printf("\\n");\n'
            
        format_string = ""
        c_args = []
        
        for item in ctx.output_item_list().expr():
            
            expr_val = self.visit(item)
            
            
            if expr_val.startswith('"') and expr_val.endswith('"'):
                format_string += expr_val[1:-1] + " "
            else:
                
                expr_text = item.getText()
                try:
                    sym = self.symbol_table.resolve(expr_text)
                    format_string += self._get_format_mask(sym.type_name) + " "
                except SemanticError:
                    
                    format_string += "%f "
                
                c_args.append(expr_val)
                
        args_str = ""
        if c_args:
            args_str = ", " + ", ".join(c_args)
            
        return self.get_indent() + f'printf("{format_string.strip()}\\n"{args_str});\n'
    

    

    def visitExpr(self, ctx: Fortran90Parser.ExprContext):
        
        expr = self.visit(ctx.level_1_expr(0))
        for i in range(1, len(ctx.level_1_expr())):
            expr += " || " + self.visit(ctx.level_1_expr(i))
        return expr

    def visitLevel_1_expr(self, ctx: Fortran90Parser.Level_1_exprContext):
        
        expr = self.visit(ctx.level_2_expr(0))
        for i in range(1, len(ctx.level_2_expr())):
            expr += " && " + self.visit(ctx.level_2_expr(i))
        return expr

    def visitLevel_2_expr(self, ctx: Fortran90Parser.Level_2_exprContext):
        
        if len(ctx.level_3_expr()) == 1:
            return self.visit(ctx.level_3_expr(0))
        
        left = self.visit(ctx.level_3_expr(0))
        right = self.visit(ctx.level_3_expr(1))
        op = ctx.OP_REL().getText().upper()
        
        op_map = {'.EQ.': '==', '.NE.': '!=', '.LT.': '<', '.LE.': '<=', '.GT.': '>', '.GE.': '>=', '/=': '!='}
        c_op = op_map.get(op, op)
        return f"{left} {c_op} {right}"

    def visitLevel_3_expr(self, ctx: Fortran90Parser.Level_3_exprContext):
        
        expr = self.visit(ctx.level_4_expr(0))
        for i in range(1, len(ctx.level_4_expr())):
            op = ctx.OP_ADD(i-1).getText()
            expr += f" {op} " + self.visit(ctx.level_4_expr(i))
        return expr

    def visitLevel_4_expr(self, ctx: Fortran90Parser.Level_4_exprContext):
        
        expr = self.visit(ctx.primary(0))
        for i in range(1, len(ctx.primary())):
            op = ctx.OP_MUL(i-1).getText()
            expr += f" {op} " + self.visit(ctx.primary(i))
        return expr

    def visitPrimary(self, ctx: Fortran90Parser.PrimaryContext):
        if ctx.NUMBER(): return ctx.NUMBER().getText()
        if ctx.STRING_LITERAL():
            val = ctx.STRING_LITERAL().getText()
            if val.startswith("'"):
                val = '"' + val[1:-1] + '"'
            return val
        if ctx.BOOL_CONST():
            return "true" if "TRUE" in ctx.BOOL_CONST().getText().upper() else "false"
        if ctx.variable():
            return self.visit(ctx.variable())
        if ctx.type_specifier():
            
            c_type, _ = self.visit(ctx.type_specifier())
            return f"({c_type})({self.visit(ctx.expr())})"
        if ctx.expr():
            return f"({self.visit(ctx.expr())})"
        if ctx.OP_NOT():
            return f"!{self.visit(ctx.primary(0))}"
        if ctx.OP_ADD():
            return f"{ctx.OP_ADD().getText()}{self.visit(ctx.primary(0))}"
    
    
    

    def visitSubprogram(self, ctx: Fortran90Parser.SubprogramContext):
        
        
        is_function = bool(ctx.KW_FUNCTION())
        
        if is_function:
            name_idx = 1 if ctx.type_specifier() else 0
            name = ctx.IDENTIFIER(name_idx).getText()
        else:
            name = ctx.IDENTIFIER(0).getText()

        func_symbol = Symbol(
            name=name, 
            type_name="VOID" if not is_function else "UNKNOWN", 
            is_function=is_function, 
            is_subroutine=not is_function
        )
        
        if is_function and ctx.type_specifier():
            c_type, f_type = self.visit(ctx.type_specifier())
            func_symbol.type_name = f_type
            
        self.symbol_table.define(func_symbol, line=ctx.start.line)
        self.symbol_table.enter_scope()
        self.current_function = func_symbol

        dummy_args = []
        if ctx.dummy_arg_list():
            dummy_args = self.visit(ctx.dummy_arg_list())
            
        self.current_dummy_args = dummy_args

        spec_code = ""
        if ctx.specification_part():
            spec_code = self.visit(ctx.specification_part())

        c_params = []
        for arg in dummy_args:
            try:
                sym = self.symbol_table.resolve(arg)
                c_arg_type = self._get_format_mask(sym.type_name).replace('%d', 'int').replace('%f', 'float').replace('%s', 'char*')
                c_params.append(f"{c_arg_type} {arg}")
            except SemanticError:
                c_params.append(f"int {arg}")

        params_str = ", ".join(c_params) if c_params else "void"
        
        ret_type = "void"
        if is_function:
            ret_type = self._get_format_mask(func_symbol.type_name).replace('%d', 'int').replace('%f', 'float').replace('%s', 'char*')
            
        c_code = f"\n{ret_type} {name}({params_str}) {{\n"
        self.indent_level += 1
        
        c_code += spec_code
        
        if ctx.execution_part():
            c_code += self.visit(ctx.execution_part())
            
        self.indent_level -= 1
        c_code += "}\n\n"
        
        self.symbol_table.exit_scope()
        self.current_function = None
        self.current_dummy_args = []
        
        return c_code

    def visitDummy_arg_list(self, ctx: Fortran90Parser.Dummy_arg_listContext):
        return [ident.getText() for ident in ctx.IDENTIFIER()]

    def visitActual_arg_list(self, ctx: Fortran90Parser.Actual_arg_listContext):
        return [self.visit(expr) for expr in ctx.expr()]

    def visitCall_stmt(self, ctx: Fortran90Parser.Call_stmtContext):
        name = ctx.IDENTIFIER().getText()
        
        self.symbol_table.resolve(name, line=ctx.start.line)
        
        args = ""
        if ctx.actual_arg_list():
            args_list = self.visit(ctx.actual_arg_list())
            args = ", ".join(args_list)
            
        return self.get_indent() + f"{name}({args});\n"

    def visitReturn_stmt(self, ctx: Fortran90Parser.Return_stmtContext):
        return self.get_indent() + "return;\n"
    def visitRead_stmt(self, ctx: Fortran90Parser.Read_stmtContext):
        if not ctx.input_item_list():
            return ""
            
        format_string = ""
        c_args = []
        
        
        for var_ctx in ctx.input_item_list().variable():
            var_name = var_ctx.IDENTIFIER().getText()
            
            try:
                
                symbol = self.symbol_table.resolve(var_name, line=ctx.start.line)
                format_string += self._get_format_mask(symbol.type_name) + " "
                
                c_var = self.visit(var_ctx)
                
                
                if symbol.type_name == "CHARACTER" and symbol.is_array:
                    c_args.append(c_var)
                else:
                    c_args.append(f"&{c_var}")
            except SemanticError:
                
                c_args.append(f"&{var_name}")
                format_string += "%d "
                
        return self.get_indent() + f'scanf("{format_string.strip()}", {", ".join(c_args)});\n'
    def visitMain_program(self, ctx: Fortran90Parser.Main_programContext):
        program_name = ctx.IDENTIFIER(0).getText() if ctx.IDENTIFIER() else "main_prog"
        
        self.symbol_table.enter_scope()
        
        c_code = f"/* Program: {program_name} */\n"
        c_code += "int main(int argc, char *argv[]) {\n"
        self.indent_level += 1
        
        if ctx.specification_part():
            c_code += self.visit(ctx.specification_part())
            
        if ctx.execution_part():
            c_code += self.visit(ctx.execution_part())
            
        c_code += f"{self.get_indent()}return 0;\n"
        self.indent_level -= 1
        c_code += "}\n\n"
        
        self.symbol_table.exit_scope()
        
        return c_code


class CompilerCore:
    """Klasa orkiestrująca całym procesem."""
    def __init__(self, input_file: str, output_file: str):
        self.input_file = input_file
        self.output_file = output_file

    def compile(self):
        try:
            print(f"[COMPILER] Rozpoczynam kompilację: {self.input_file} -> {self.output_file}")
            
            builder = ASTBuilder(self.input_file)
            tree, token_stream = builder.build()
            
            visitor = CodeGeneratorVisitor(token_stream)
            c_code = visitor.visit(tree)
            
            with open(self.output_file, 'w', encoding='utf-8') as f:
                f.write(c_code)
            print("\033[92m[SUKCES] Kompilacja zakończona sukcesem\033[0m")
        except CompilerException as e:
            print(f"\n\033[91m[ERROR] BŁĄD KOMPILACJI:\n{e.msg}\033[0m")
            sys.exit(1)
        except Exception as e:
            print(f"\n\033[91m[CRITICAL ERROR] KRYTYCZNY BŁĄD WEWNĘTRZNY:\n{e}\033[0m")
            sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Użycie: python main.py <plik_zrodlowy.f90> [plik_wynikowy.c]")
        sys.exit(1)

    input_path = sys.argv[1]
    
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        output_path = input_path.rsplit('.', 1)[0] + ".c"

    compiler = CompilerCore(input_path, output_path)
    compiler.compile()

if __name__ == "__main__":
    main()