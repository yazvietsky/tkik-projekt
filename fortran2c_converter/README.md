# Dokumentacja Projektu: Konwerter Fortran 90 do C

## Temat projektu

Kompilator źródło-źródło (Source-to-Source Compiler) dla podzbioru języka Fortran 90 do języka C.

---

## Dane studenta

- Imię i nazwisko: 
    - Mateusz Jaźwiecki
    - Mateusz Kalandyk


- Dane kontaktowe:
    - mjazwiecki@student.agh.edu.pl
    - mkalandyk@student.agh.edu.pl

---

# Założenia programu

## Ogólne cele programu

Zbudowanie narzędzia dokonującego analizy leksykalnej, składniowej oraz semantycznej kodu napisanego w języku Fortran 90, a następnie przetłumaczenie go na semantycznie równoważny, poprawny i gotowy do uruchomienia kod w języku C.

## Rodzaj translatora

Kompilator źródło-źródło (transpiler).

## Planowany wynik działania programu

Plik tekstowy o rozszerzeniu `.c` zawierający wygenerowany kod w języku C, który można poddać bezpośredniej kompilacji za pomocą standardowych narzędzi (np. `gcc`).

Program samodzielnie rozwiązuje m.in. problemy z indeksowaniem tablic (konwersja 1-based na 0-based) oraz kolejnością deklaracji funkcji w języku C.

## Planowany język implementacji

Python 3 (zalecana wersja <3.13 ze względu na wsparcie modułu `typing`).

## Sposób realizacji skanera/parsera

Zastosowanie zewnętrznego generatora parserów LL(*) – ANTLR4 (ANother Tool for Language Recognition).

Narzędzie to na podstawie zdefiniowanej gramatyki automatycznie generuje klasy Leksera, Parsera oraz framework Wizytatora dla języka Python.

---

# Opis tokenów

Tokeny (symbole leksykalne) zdefiniowane w pliku gramatyki `Fortran90.g4`.

Słowa kluczowe są niewrażliwe na wielkość liter (Case Insensitive) dzięki użyciu fragmentów w ANTLR.

| Kategoria | Token (Reguła) | Dopasowywany ciąg (przykłady) |
|---|---|---|
| Słowa kluczowe (Struktura) | `KW_PROGRAM`, `KW_END`, `KW_IMPLICIT`, `KW_NONE`, `KW_CONTAINS` | `PROGRAM`, `END`, `IMPLICIT NONE`, `CONTAINS` |
| Słowa kluczowe (Podprogramy) | `KW_SUBROUTINE`, `KW_FUNCTION`, `KW_CALL`, `KW_RETURN` | `SUBROUTINE`, `FUNCTION`, `CALL`, `RETURN` |
| Słowa kluczowe (Typy i Atrybuty) | `KW_INTEGER`, `KW_REAL`, `KW_LOGICAL`, `KW_CHARACTER`, `KW_INTENT`, `KW_IN`, `KW_OUT` | `INTEGER`, `REAL`, `INTENT`, `IN` |
| Instrukcje sterujące | `KW_IF`, `KW_THEN`, `KW_ELSE`, `KW_DO` | `IF`, `THEN`, `ELSE`, `DO` |
| Operacje I/O | `KW_PRINT`, `KW_READ` | `PRINT`, `READ` |
| Operatory Relacyjne | `OP_REL` | `==`, `/=`, `<`, `<=`, `>`, `>=`, `.EQ.`, `.LT.` |
| Operatory Arytmetyczne | `OP_ADD`, `OP_MUL` | `+`, `-`, `*`, `/` |
| Operatory Logiczne | `OP_AND`, `OP_OR`, `OP_NOT` | `.AND.`, `.OR.`, `.NOT.` |
| Interpunkcja / Przypisanie | `OP_ASSIGN`, `PUNCT_COMMA`, `PUNCT_LPAREN`, `PUNCT_RPAREN`, `PUNCT_DBLCOLON` | `=`, `,`, `(`, `)`, `::` |
| Wartości i Stałe | `NUMBER`, `STRING_LITERAL`, `BOOL_CONST` | `15`, `3.14`, `'Tekst'`, `.TRUE.`, `.FALSE.` |
| Identyfikatory | `IDENTIFIER` | `zmienna1`, `OBLICZ_SUME` |
| Białe znaki i komentarze | `COMMENT`, `WS`, `terminator` | `! Komentarz`, `\n`, `\r\n` |

---

# Gramatyka formatu

Poniżej znajduje się kompletna gramatyka syntaktyczna parsera dla wspieranego podzbioru języka Fortran 90 w notacji generatora ANTLR4 (z wyłączeniem reguł leksykalnych opisanych w tabeli wyżej).

Zapewnia ona poprawne priorytety operatorów (logiczne vs relacyjne vs matematyczne).

```antlr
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
    : KW_INTEGER | KW_REAL | KW_LOGICAL | KW_CHARACTER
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

execution_part
    : executable_construct+
    ;

executable_construct
    : action_stmt | if_construct | do_construct | terminator
    ;

action_stmt
    : assignment_stmt | print_stmt | read_stmt | call_stmt | return_stmt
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
    | type_specifier PUNCT_LPAREN expr PUNCT_RPAREN
    | NUMBER
    | BOOL_CONST
    | STRING_LITERAL
    | PUNCT_LPAREN expr PUNCT_RPAREN
    ;
```
# Informacje o stosowanych generatorach skanerów/parserów i pakietach zewnętrznych

Projekt korzysta w całości ze środowiska i narzędzi ANTLR w wersji 4 (`antlr4`).

Do przetłumaczenia gramatyki `.g4` na klasy wykorzystano program-generator napisany w Javie:

```bash
antlr-4.x-complete.jar
```
```bash
sudo apt install antlr4
```
Do uruchomienia i integracji parsera z autorską logiką w pliku `main.py` wykorzystano oficjalny pakiet uruchomieniowy dla języka Python, zdefiniowany w pliku `requirements.txt`:

```txt
antlr4-python3-runtime>=4.13.0
```

---

# Krótka instrukcja obsługi

## Instalacja zależności środowiskowych (Python)

Utworzenie wirtualnego środowiska (zalecane) i instalacja biblioteki wykonawczej:

```bash
python -m venv .venv
source .venv/bin/activate  # (Dla Windows: .venv\Scripts\activate)
pip install -r requirements.txt
```

## Generowanie plików Parsera

(Wymagane tylko po modyfikacji pliku `.g4`)

```bash
antlr4 -Dlanguage=Python3 Fortran90.g4 -visitor -o generated/
```

## Uruchomienie Kompilatora

Program przyjmuje plik wejściowy `.f90` oraz (opcjonalnie) nazwę docelowego pliku `.c`.

```bash
python main.py wejscie.f90 wyjscie.c
```

## Kompilacja docelowa

Wygenerowany plik można skompilować standardowym kompilatorem:

```bash
gcc -o program wyjscie.c
./program
```

---

# Przykład użycia

## Kod wejściowy w Fortran 90 (`test.f90`)

```fortran
PROGRAM Przyklad
    IMPLICIT NONE
    INTEGER :: limit, i
    REAL :: tablica(10)

    limit = 5

    DO i = 1, limit, 1
        tablica(i) = (REAL(i) * 2.0)
    END DO

    CALL Wypisz(tablica(1))

CONTAINS

    SUBROUTINE Wypisz(wartosc)
        REAL, INTENT(IN) :: wartosc
        PRINT *, "Pierwszy element to: ", wartosc
    END SUBROUTINE Wypisz

END PROGRAM Przyklad
```

## Generowany kod wyjściowy w C (`test.c`)

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>

void Wypisz(float wartosc) {
    printf("Pierwszy element to:  %f\n", wartosc);
}

/* Program: Przyklad */
int main(int argc, char *argv[]) {

    /* IMPLICIT NONE */

    int limit, i;
    float tablica[10 + 1];

    limit = 5;

    for (i = 1; i <= limit; i += 1) {
        tablica[i] = ((float)(i) * 2.0);
    }

    Wypisz(tablica[1]);

    return 0;
}
```

---

# Inne informacje zależne od tematu

Projekt został wyposażony w zaawansowane autorskie mechanizmy rozwiązujące typowe różnice paradygmatowe między Fortranem a C.

## System Ochrony Indeksów Tablic (0-based vs 1-based)

Fortran domyślnie zaczyna indeksowanie od 1, język C od 0.

Kompilator w fazie deklaracji rozszerza zarezerwowaną pamięć o jeden indeks (`tablica[Rozmiar + 1]`), co pozwala zachować pętle w formacie Fortran-owym (`for(i=1...)`) bez ryzyka wywołania błędu `Segmentation Fault`.

## Inteligentna Tabela Symboli (Symbol Table)

Kompilator rejestruje zmienne i funkcje w dedykowanej klasie kontrolującej zasięgi (Scopes).

Chroni to przed podwójnymi deklaracjami, zarządza pamięcią parametrów (ignorowanie ponownych deklaracji w ciele funkcji) oraz decyduje w locie, czy nawiasy `()` powinny zostać zamienione na `[]` (dla tablic) czy pozostać `()` (dla wywołań funkcji).

## Forward Reference Resolver

Ponieważ w języku C funkcje pomocnicze zazwyczaj muszą być zdefiniowane przed funkcją `main()`, wizytator używający bloku `CONTAINS` przesuwa definicje funkcji na samą górę wynikowego pliku niezależnie od tego, gdzie zostały zadeklarowane wewnątrz struktury programu źródłowego.

## Custom Error Handling

Standardowe, „zgadujące” mechanizmy naprawcze ANTLR zostały wyłączone.

Zaimplementowano klasę bazującą na `ErrorListener`, która przerywa pracę przy pierwszej niezgodności leksykalnej lub naruszeniu tabeli symboli, zwracając użytkownikowi czytelny komunikat z precyzyjnym wskazaniem linii i kolumny usterki.