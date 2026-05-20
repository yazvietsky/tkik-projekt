PROGRAM TestKompilatora
    IMPLICIT NONE
    INTEGER :: i, n
    REAL :: sum, arr(5)

    PRINT *, "--- Kalkulator Sumy ---"
    PRINT *, "Podaj liczbe elementow (max 5):"
    READ *, n

    IF (n > 5) THEN
        PRINT *, "Za duzo! Ustawiam na 5."
        n = 5
    END IF

    sum = 0.0
    DO i = 1, n, 1
        arr(i) = i * 1.5
        sum = sum + arr(i)
    END DO

    CALL WypiszSume(sum)
END PROGRAM TestKompilatora

SUBROUTINE WypiszSume(wynik)
    REAL :: wynik
    PRINT *, "Obliczona suma wynosi: ", wynik
END SUBROUTINE WypiszSume