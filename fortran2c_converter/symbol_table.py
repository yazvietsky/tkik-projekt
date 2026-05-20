from dataclasses import dataclass, field
from typing import List, Dict, Optional
from error_handler import SemanticError





@dataclass
class Symbol:
    """
    Reprezentuje pojedynczy identyfikator w kodzie (zmienną, tablicę, funkcję).
    """
    name: str
    type_name: str  
    is_array: bool = False
    dimensions: List[str] = field(default_factory=list) 
    
    is_function: bool = False
    is_subroutine: bool = False
    return_type: Optional[str] = None
    parameters: List['Symbol'] = field(default_factory=list)


class SymbolTable:
    def __init__(self):
        
        self.scopes: List[Dict[str, Symbol]] = [{}]

    def enter_scope(self):
        """Otwiera nowy, lokalny zasięg (np. wchodząc do funkcji lub pętli)."""
        self.scopes.append({})

    def exit_scope(self):
        """Zamyka aktualny zasięg, niszcząc lokalne zmienne."""
        if len(self.scopes) > 1:
            self.scopes.pop()

    def define(self, symbol: Symbol, line: int = None):
        """
        Rejestruje nowy symbol w aktualnym zasięgu.
        Rzuca SemanticError w przypadku próby podwójnej deklaracji.
        """
        current_scope = self.scopes[-1]
        name_lower = symbol.name.lower()
        
        if name_lower in current_scope:
            raise SemanticError(f"Identyfikator '{symbol.name}' został już zadeklarowany w tym zasięgu.", line)
        
        current_scope[name_lower] = symbol

    def resolve(self, name: str, line: int = None) -> Symbol:
        """
        Szuka symbolu od najgłębszego zasięgu do globalnego.
        Rzuca SemanticError, jeśli symbol nie istnieje.
        """
        name_lower = name.lower()
        
        for scope in reversed(self.scopes):
            if name_lower in scope:
                return scope[name_lower]
                
        raise SemanticError(f"Użycie niezadeklarowanego identyfikatora '{name}'.", line)

    def is_compatible(self, target_type: str, source_type: str) -> bool:
        """
        Sprawdza zgodność typów przy przypisaniu lub wyliczaniu wyrażeń.
        Pozwala na bezpieczne, niejawne rzutowania (np. INTEGER na REAL).
        """
        if not target_type or not source_type:
            return False
            
        target = target_type.upper()
        source = source_type.upper()
        
        if target == source:
            return True
            
        if target == "REAL" and source == "INTEGER":
            return True
            
        return False