# EST: net savings from serving outplaced students in district. Rates from District FY28 reduction plan
# (certified $68K + $15K benefits; classified $38K + $15K). Room staffing is OUR assumption.
TEACH=68000+15000; PARA=38000+15000
ROOM=TEACH+2*PARA+0.5*TEACH   # 1 teacher, 2 paras, 0.5 FTE social worker at certified rate
LOW,HIGH=76047,96733          # FY25 AFR tuition only / FY23 ESSA tuition+transport (2025 $)
print('room cost',ROOM)
for n in (16,33,67):
    rooms=-(-n//8)
    g1,g2=n*LOW,n*HIGH; c=rooms*ROOM
    print(n,rooms,round(g1),round(g2),round(c),round(g1-c),round(g2-c))
