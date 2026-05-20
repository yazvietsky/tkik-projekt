PROGRAM AdvancedTest
    IMPLICIT NONE
    
    INTEGER :: limit, i, evenCount
    REAL :: dataArr(15), currentVal, totalSum
    LOGICAL :: isProcessing

    PRINT *, "--- Zaawansowany Test Kompilatora ---"
    PRINT *, "Podaj liczbe iteracji (max 15): "
    READ *, limit

    isProcessing = .FALSE.
    
    IF (limit .GT. 0 .AND. limit .LE. 15) THEN
        isProcessing = .TRUE.
        PRINT *, "Rozpoczynam przetwarzanie..."
    ELSE
        PRINT *, "Limit poza zakresem! Ustawiam domyslnie na 10."
        limit = 10
        isProcessing = .TRUE.
    END IF

    totalSum = 0.0
    evenCount = 0

    DO i = 1, limit, 1
        currentVal = ObliczWartosc(i)
        dataArr(i) = currentVal
        totalSum = totalSum + dataArr(i)

        IF ( (i / 2) * 2 == i ) THEN
            evenCount = evenCount + 1
        END IF
    END DO

    CALL PodsumujWyniki(totalSum, evenCount)
    
CONTAINS

    FUNCTION ObliczWartosc(index)
        INTEGER, INTENT(IN) :: index
        REAL :: ObliczWartosc
        
        ObliczWartosc = (REAL(index) * 3.14) / 2.0 + 5.5
    END FUNCTION ObliczWartosc


    SUBROUTINE PodsumujWyniki(suma, parzyste)
        REAL, INTENT(IN) :: suma
        INTEGER, INTENT(IN) :: parzyste
        
        PRINT *, "========================="
        PRINT *, "Laczna suma elementow wynosi: ", suma
        PRINT *, "Liczba parzystych krokow: ", parzyste
        PRINT *, "========================="
    END SUBROUTINE PodsumujWyniki

END PROGRAM AdvancedTest