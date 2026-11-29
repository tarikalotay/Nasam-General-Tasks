# Two United's brand constellation — mcp_read.orders aggregation 17 Aug 2026 (revenue view
# no longer serves deactivated brands; orders-based, non-cancelled, totalAmount).
# (brand, channel, ym, gmv, orders)
TWO_M=[
("Bonita","Jahez","2025-12",449.56,3),("Bonita","Jahez","2026-01",1079.25,9),("Bonita","Jahez","2026-03",487.96,4),
("Bonita","Trendyol","2026-01",117.00,1),
("brio","Jahez","2025-12",1343.45,5),("brio","Jahez","2026-01",2456.81,14),("brio","Jahez","2026-03",1677.37,10),
("brio","Trendyol","2026-05",896.39,4),("brio","Trendyol","2026-06",385.09,2),
("circles","Jahez","2025-12",269.57,2),("circles","Jahez","2026-01",310.00,6),("circles","Jahez","2026-02",300.00,4),
("circles","Jahez","2026-03",330.00,4),("circles","Jahez","2026-04",378.00,3),("circles","Jahez","2026-05",668.00,5),
("circles","Trendyol","2026-04",48.00,1),
("Feel","Jahez","2025-12",801.75,6),("Feel","Jahez","2026-01",1047.00,6),("Feel","Jahez","2026-02",1068.00,8),
("Feel","Jahez","2026-03",3214.00,13),("Feel","Jahez","2026-04",1219.00,8),("Feel","Jahez","2026-05",1193.00,8),
("Feel","Jahez","2026-06",125.00,1),
("labelle","Jahez","2025-12",5377.58,26),("labelle","Jahez","2026-01",8006.86,33),("labelle","Jahez","2026-02",647.96,2),
("labelle","Jahez","2026-03",7216.83,26),("labelle","Jahez","2026-04",3072.00,7),("labelle","Jahez","2026-05",2723.00,6),
("labelle","Jahez","2026-06",389.00,1),
("labelle","Trendyol","2025-11",198.00,1),("labelle","Trendyol","2025-12",1825.62,9),("labelle","Trendyol","2026-04",338.26,1),
("Reefi","Jahez","2025-12",7960.01,45),("Reefi","Jahez","2026-01",16919.59,100),("Reefi","Jahez","2026-02",7725.00,41),
("Reefi","Jahez","2026-03",17372.35,82),("Reefi","Jahez","2026-04",7113.00,38),("Reefi","Jahez","2026-05",10864.82,59),
("Reefi","Jahez","2026-06",1179.55,6),
("Reefi","Trendyol","2025-11",1949.46,16),("Reefi","Trendyol","2025-12",3732.18,25),("Reefi","Trendyol","2026-01",891.40,8),
("Reefi","Trendyol","2026-02",884.10,7),("Reefi","Trendyol","2026-03",1210.55,17),("Reefi","Trendyol","2026-04",4728.50,39),
("Reefi","Trendyol","2026-05",6300.00,57),("Reefi","Trendyol","2026-06",2931.00,23),
]
# Sonbol Salla from its integration date (13 Aug 2026), by month — refreshed 29 Nov 2026.
# October was restated down this week, 459,038.29 / 1093 -> 458,243.01 / 1090 (three orders, 795.28).
# October is a closed, invoiced month; see rev5.RESTATED for what a restatement does and does not
# mean. Sonbol is commissioned at 2%, so 15.91 of commission sits on GMV no longer reported.
SONBOL_FROM_INTEGRATION={"2026-08":(556932.30,2173),"2026-09":(672806.96,2571),"2026-10":(458243.01,1090)}
