# Детали BMW, которые пока не перестроены: номера, объект, материал, дробление при сглаживании.
def R(s):
    r = []
    for q in s.split(): a = [int(t) for t in q.split('-')]; r += range(a[0], a[-1]+1)
    return r
CABIN = [(R(n), o, m, k) for n, o, m, k in (
 ('579', 'Dash_Top', 'dash_top', 4), ('580 589', 'Dash_Low', 'dash_low', 4), ('600', 'Dash_GloveBox', 'dash_low', 4), ('601', 'Dash_GloveBox', 'alu', 3), ('581 583', 'Dash_Trim', 'alu', 4), ('585', 'Dash_Cluster', 'piano', 4), ('586', 'Dash_Light', 'piano', 4), ('588 590', 'Dash_Vents', 'plastic_smooth', 4),
 ('592', 'Dash_Screen', 'glass_black', 3), ('599', 'Dash_Screen', 'alu', 3), ('602 603', 'Column', 'dash_low', 4), ('616 621', 'Pedals', 'steel', 3), ('598 606 607 609 610 612', 'Column', 'plastic', 3),
 ('433', 'Roof_Liner', 'roof', 3), ('837-840 849 850', 'Pillars', 'roof', 3), ('843-846 841 842 855 856 860 861', 'Pillars_Low', 'plastic', 3), ('851 852 866 867', 'Sills', 'alu', 3), ('836 848', 'Overhead', 'plastic', 3), ('847', 'Mirror_Inside', 'plastic_smooth', 4), ('869', 'Mirror_Inside', 'glass_black', 3),
 ('439', 'Console_Side', 'leather', 4), ('853 854', 'Console_Low', 'dash_low', 4), ('835', 'Console_Trim', 'decor', 4), ('858 859 862', 'Console_Trim', 'satin_silver', 4), ('865', 'Console_Trim', 'chrome', 3), ('873', 'Console_Tray', 'plastic_smooth', 2), ('857 863 864 868 870 874-878', 'Shifter', 'piano', 4), ('446 447', 'Console_Lid', 'leather', 4),
 ('503', 'Console_Rear', 'dash_low', 3), ('505 506 507 510 511 516-518 871 872', 'Floor', 'carpet', 2), ('435 441-443', 'Cargo', 'carpet', 2), ('434 436-438 440 444 445 448-459 461-497 501 504 508 509 519 520', 'Cargo_Trim', 'plastic', 2),
 ('498-500 502 512-515 834 521 522', 'Hidden', 'black', 1),
 ('523-535', 'Seat_RL', 'leather', 4), ('536-548', 'Seat_RR', 'leather', 4), ('879-890', 'Seat_R_Parts', 'plastic', 1),
 ('954 956 962 963', 'Seat_FL', 'leather', 5), ('955', 'Seat_FL_Head', 'leather', 5), ('970 972 978 979', 'Seat_FR', 'leather', 5), ('971', 'Seat_FR_Head', 'leather', 5), ('957 958 960', 'Seat_FL_Shell', 'plastic', 4), ('973 974 976', 'Seat_FR_Shell', 'plastic', 4), ('961', 'Seat_FL_Shell', 'leather_smooth', 4), ('977', 'Seat_FR_Shell', 'leather_smooth', 4), ('959 964-969 1046', 'Seat_FL_Shell', 'plastic_smooth', 4), ('975 980-985 1047', 'Seat_FR_Shell', 'plastic_smooth', 4),
 ('8', 'DoorB_L', 'dash_low', 4), ('3', 'DoorB_L', 'dash_low', 4), ('10 15', 'DoorB_L', 'leather', 4), ('4', 'DoorB_L', 'satin_graphite', 4), ('11', 'DoorB_L', 'rib', 4), ('9 27', 'DoorB_L', 'plastic_smooth', 4), ('20 21', 'DoorB_L_Handle', 'satin_silver', 4), ('1 2 5-7 12-14 16-19 22-26 28-55', 'DoorB_L_Frame', 'plastic', 3),
 ('63', 'DoorB_R', 'dash_low', 4), ('58', 'DoorB_R', 'dash_low', 4), ('65 70', 'DoorB_R', 'leather', 4), ('59', 'DoorB_R', 'satin_graphite', 4), ('66', 'DoorB_R', 'rib', 4), ('64 82', 'DoorB_R', 'plastic_smooth', 4), ('75 76', 'DoorB_R_Handle', 'satin_silver', 4), ('56 57 60-62 67-69 71-74 77-81 83-110', 'DoorB_R_Frame', 'plastic', 3))]
