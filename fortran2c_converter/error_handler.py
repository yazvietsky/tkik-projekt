from antlr4.error.ErrorListener import ErrorListener

class CompilerException(Exception):
    """
    Główna, bazowa klasa wyjątków kompilatora.
    Wszystkie specyficzne błędy dziedziczą po tej klasie.
    """
    pass


class CompilerSyntaxError(CompilerException):
    """
    Wyjątek zgłaszany przez lekser lub parser.
    Przechowuje informacje o dokładnym położeniu błędu w kodzie.
    """
    def __init__(self, line: int, column: int, msg: str):
        self.line = line
        self.column = column
        self.msg = msg
        super().__init__(f"Błąd Składniowy [Linia {line}:{column}]: {msg}")


class SemanticError(CompilerException):
    """
    Wyjątek rzucany przez wizytatora lub Tabelę Symboli.
    Służy do zgłaszania błędów takich jak: podwójna deklaracja, 
    niezgodność typów czy użycie niezadeklarowanej zmiennej.
    """
    def __init__(self, msg: str, line: int = None):
        self.line = line
        self.msg = msg
        prefix = f"Błąd Semantyczny [Linia {line}]: " if line else "Błąd Semantyczny: "
        super().__init__(f"{prefix}{msg}")


class CustomErrorListener(ErrorListener):
    """
    Nadpisuje domyślne, pobłażliwe zachowanie ANTLR4.
    Zamiast kontynuować parsowanie po napotkaniu błędu, 
    natychmiast rzuca wyjątek CompilerSyntaxError.
    """
    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        clean_msg = msg.replace('\n', ' ').replace('\r', ' ')
        raise CompilerSyntaxError(line, column, clean_msg)