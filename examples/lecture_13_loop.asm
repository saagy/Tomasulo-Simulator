; Lecture 13 slide 3. Set R1=80, F2=1.33 and double values in memory.
LOOP: L.D F0, 0(R1)
MUL.D F4, F0, F2
S.D F4, 0(R1)
SUBI R1, R1, #8
BNEZ R1, LOOP
