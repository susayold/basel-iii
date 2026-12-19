const creditStudy=[
 {
  "name": "Decision",
  "title": "Can lending grow by 15%?",
  "vn": "Có thể tăng dư nợ 15%?",
  "scope": "STATIC VIEW   /   20% PROPERTY HAIRCUT   /   VND BN",
  "src": "scenario-grid",
  "dims": [
   "Allocation"
  ],
  "metrics": [
   "CAR",
   "Tier 1",
   "CET1",
   "RWA",
   "Headroom"
  ],
  "rows": [
   [
    "SME",
    0.11320857072127813,
    0.08511922610622417,
    0.07830968801772623,
    1174.822711325,
    -2.104611802375
   ],
   [
    "Balanced",
    0.11437062141838786,
    0.08599294843487809,
    0.07911351256008783,
    1162.88604845,
    -0.73189557175
   ],
   [
    "Housing",
    0.11567674573727685,
    0.08697499679494498,
    0.0800169970513494,
    1149.7557192875,
    0.7780922819375
   ]
  ],
  "charts": [
   [
    "Capital ratios",
    0,
    1,
    2
   ],
   [
    "Total RWA · VND bn",
    3
   ]
  ],
  "cards": [
   0,
   3,
   4
  ],
  "vi": "Khi giá nhà giảm 20%, chỉ phương án ưu tiên nhà ở đạt giới hạn trong phép tính tĩnh. CAR đạt 11,57%, cao hơn mục tiêu 11,50% khoảng 7 điểm cơ bản.",
  "headline": "Only housing-led growth clears the static limits. The three-year adverse path needs separate funding.",
  "action": "So sánh ba cơ cấu theo cùng mức tăng 15%. Đối chiếu lại trên đường vốn ba năm ở trang 08.",
  "anchor": "Housing",
  "ratios": {},
  "id": "01",
  "layout": "wide",
  "filter": "Allocation",
  "options": [
   "SME",
   "Balanced",
   "Housing"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/scenario-grid.csv",
  "formats": [
   "0.00%",
   "0.00%",
   "0.00%",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Decision CAR": "VAR pick = SELECTEDVALUE('Decision'[Allocation], \"Housing\") RETURN CALCULATE(MAX('Decision'[Input Decision CAR]), 'Decision'[Allocation] = pick)",
   "Decision Tier 1": "VAR pick = SELECTEDVALUE('Decision'[Allocation], \"Housing\") RETURN CALCULATE(MAX('Decision'[Input Decision Tier 1]), 'Decision'[Allocation] = pick)",
   "Decision CET1": "VAR pick = SELECTEDVALUE('Decision'[Allocation], \"Housing\") RETURN CALCULATE(MAX('Decision'[Input Decision CET1]), 'Decision'[Allocation] = pick)",
   "Decision RWA": "VAR pick = SELECTEDVALUE('Decision'[Allocation], \"Housing\") RETURN CALCULATE(MAX('Decision'[Input Decision RWA]), 'Decision'[Allocation] = pick)",
   "Decision Headroom": "VAR pick = SELECTEDVALUE('Decision'[Allocation], \"Housing\") RETURN CALCULATE(MAX('Decision'[Input Decision Headroom]), 'Decision'[Allocation] = pick)"
  }
 },
 {
  "name": "Segments",
  "title": "Where does credit RWA sit?",
  "vn": "RWA tập trung ở đâu?",
  "scope": "SYNTHETIC BOOK   /   CLOSING POSITION   /   VND BN",
  "src": "loan-rwa-after",
  "dims": [
   "Segment"
  ],
  "metrics": [
   "Facilities",
   "Net exposure",
   "Credit RWA",
   "Density",
   "Undrawn"
  ],
  "rows": [
   [
    "Corporate",
    24,
    196.89,
    228.35625,
    1.1598163949413378,
    24.0
   ],
   [
    "Residential",
    199,
    210.7035,
    75.4134325,
    0.3579125762030531,
    0.0
   ],
   [
    "Retail",
    1494,
    162.4228,
    121.8171,
    0.75,
    18.6
   ],
   [
    "SME",
    158,
    573.2984,
    487.30364,
    0.85,
    82.6
   ]
  ],
  "charts": [
   [
    "Net exposure and RWA",
    1,
    2
   ],
   [
    "RWA / net exposure",
    3
   ]
  ],
  "cards": [
   0,
   2,
   3
  ],
  "vi": "SME chiếm 487,30 trong 912,89 tỷ đồng RWA tín dụng khách hàng. Cần tách tác động của quy mô khỏi mật độ RWA.",
  "headline": "SMEs contribute VND 487.30bn of customer credit RWA. Separate exposure size from risk density.",
  "action": "Chọn từng phân khúc và đối chiếu RWA với dư nợ sau quy đổi và dự phòng.",
  "anchor": null,
  "ratios": {
   "3": [
    2,
    1
   ]
  },
  "id": "02",
  "layout": "rail",
  "filter": "Segment",
  "options": [
   "Corporate",
   "Residential",
   "Retail",
   "SME"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/loan-rwa-after.csv",
  "formats": [
   "#,0",
   "#,0.00",
   "#,0.00",
   "0.00%",
   "#,0.00"
  ],
  "dax": {
   "Segments Facilities": "SUM('Segments'[Input Segments Facilities])",
   "Segments Net exposure": "SUM('Segments'[Input Segments Net exposure])",
   "Segments Credit RWA": "SUM('Segments'[Input Segments Credit RWA])",
   "Segments Density": "DIVIDE(SUM('Segments'[Input Segments Credit RWA]), SUM('Segments'[Input Segments Net exposure]))",
   "Segments Undrawn": "SUM('Segments'[Input Segments Undrawn])"
  }
 },
 {
  "name": "Movement",
  "title": "What drove the RWA change?",
  "vn": "Yếu tố làm thay đổi RWA",
  "scope": "FACILITY BRIDGE   /   VND BN",
  "src": "movement-by-facility",
  "dims": [
   "Segment"
  ],
  "metrics": [
   "Opening",
   "Closing",
   "Entries",
   "Exits",
   "Exposure move",
   "Weight move",
   "Change"
  ],
  "rows": [
   [
    "Corporate",
    207.9323,
    228.35625,
    0.0,
    0.0,
    1.55085,
    18.8731,
    20.42395
   ],
   [
    "Residential",
    70.75875,
    75.4134325,
    3.6,
    -0.88,
    0.689655,
    1.2450275,
    4.6546825
   ],
   [
    "Retail",
    119.44125,
    121.8171,
    2.25,
    -1.04625,
    1.1721,
    0.0,
    2.37585
   ],
   [
    "Sme",
    477.615,
    487.30364,
    11.9,
    -6.7405,
    4.52914,
    0.0,
    9.68864
   ]
  ],
  "charts": [
   [
    "Opening and closing RWA",
    0,
    1
   ],
   [
    "New facilities · RWA",
    2
   ]
  ],
  "cards": [
   0,
   1,
   6
  ],
  "vi": "RWA tăng 37,14 tỷ đồng. Thay đổi trọng số đóng góp 20,12 tỷ, tăng dư nợ đóng góp 7,94 tỷ và phần còn lại do khoản mới trừ khoản rời danh mục.",
  "headline": "Risk weights explain VND 20.12bn of the VND 37.14bn net increase. Trace the largest moves to individual loans.",
  "action": "Gộp theo phân khúc cuối kỳ, dùng phân khúc đầu kỳ cho khoản đã rời danh mục. Đối chiếu C001 trên trang cầu nối.",
  "anchor": null,
  "ratios": {},
  "id": "03",
  "layout": "wide",
  "filter": "Segment",
  "options": [
   "Corporate",
   "Residential",
   "Retail",
   "Sme"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/movement-by-facility.csv",
  "formats": [
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Movement Opening": "SUM('Movement'[Input Movement Opening])",
   "Movement Closing": "SUM('Movement'[Input Movement Closing])",
   "Movement Entries": "SUM('Movement'[Input Movement Entries])",
   "Movement Exits": "SUM('Movement'[Input Movement Exits])",
   "Movement Exposure move": "SUM('Movement'[Input Movement Exposure move])",
   "Movement Weight move": "SUM('Movement'[Input Movement Weight move])",
   "Movement Change": "SUM('Movement'[Input Movement Change])"
  }
 },
 {
  "name": "Capital",
  "title": "Three-year capital path",
  "vn": "Lộ trình vốn ba năm",
  "scope": "ADVERSE   /   15% GROWTH   /   NO NEW EQUITY",
  "src": "capital-plan",
  "dims": [
   "Year"
  ],
  "metrics": [
   "CAR",
   "Tier 1",
   "CET1",
   "Capital",
   "Total RWA",
   "Headroom"
  ],
  "rows": [
   [
    "Y1",
    0.12483760877467778,
    0.09545505458119438,
    0.08833201114034991,
    140.2070447122,
    1123.115430425,
    11.048770213325001
   ],
   [
    "Y2",
    0.1112021415042506,
    0.08423285153157231,
    0.07769484184122605,
    136.068493955825,
    1223.6139710548998,
    -4.6471127154884995
   ],
   [
    "Y3",
    0.10856895343421057,
    0.08416527514743687,
    0.07824923192640082,
    146.812928003183,
    1352.255164660375,
    -8.696415932760123
   ]
  ],
  "charts": [
   [
    "Capital ratios",
    0,
    1,
    2
   ],
   [
    "Total RWA · VND bn",
    4
   ]
  ],
  "cards": [
   0,
   4,
   5
  ],
  "vi": "Không tăng vốn, CAR giảm từ 12,48% xuống 11,12% rồi 10,86%. Năm thứ hai là lần đầu thấp hơn mục tiêu nội bộ.",
  "headline": "The adverse 15% plan first falls below 11.50% in year two. Year three leaves a VND 8.70bn shortfall.",
  "action": "Kiểm tra cả CET1 và Tier 1 ở từng năm. Mọi giá trị tiền tệ trên trang dùng tỷ đồng.",
  "anchor": "Y3",
  "ratios": {},
  "id": "04",
  "layout": "trend",
  "filter": "Year",
  "options": [
   "Y1",
   "Y2",
   "Y3"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/capital-plan.csv",
  "formats": [
   "0.00%",
   "0.00%",
   "0.00%",
   "#,0.00",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Capital CAR": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital CAR]), 'Capital'[Year] = pick)",
   "Capital Tier 1": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital Tier 1]), 'Capital'[Year] = pick)",
   "Capital CET1": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital CET1]), 'Capital'[Year] = pick)",
   "Capital Capital": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital Capital]), 'Capital'[Year] = pick)",
   "Capital Total RWA": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital Total RWA]), 'Capital'[Year] = pick)",
   "Capital Headroom": "VAR pick = SELECTEDVALUE('Capital'[Year], \"Y3\") RETURN CALCULATE(MAX('Capital'[Input Capital Headroom]), 'Capital'[Year] = pick)"
  }
 },
 {
  "name": "Provision",
  "title": "How arrears consume capital",
  "vn": "Nợ xấu và vốn giữ lại",
  "scope": "ADVERSE   /   15% GROWTH   /   VND BN",
  "src": "capital-plan",
  "dims": [
   "Year"
  ],
  "metrics": [
   "New NPL",
   "Cures",
   "Writeoffs",
   "Closing NPL",
   "Provision cost",
   "Retained"
  ],
  "rows": [
   [
    "Y1",
    31.831101,
    0.0,
    0.0,
    31.831101,
    19.0573806,
    7.2070447122
   ],
   [
    "Y2",
    53.47624952,
    4.77466515,
    3.1831101,
    77.34957527,
    34.307803025,
    -4.138550756375
   ],
   [
    "Y3",
    46.40550039,
    15.469914876,
    7.734957011,
    100.550203773,
    22.78874027,
    10.744434047358
   ]
  ],
  "charts": [
   [
    "New and closing NPL",
    0,
    3
   ],
   [
    "Cures vs write-offs",
    1,
    2
   ]
  ],
  "cards": [
   0,
   3,
   5
  ],
  "vi": "Năm thứ hai phát sinh 53,48 tỷ đồng nợ xấu và lợi nhuận giữ lại âm 4,14 tỷ đồng. Cuối năm thứ ba, nợ xấu còn 100,55 tỷ đồng.",
  "headline": "New NPLs peak in year two as retained earnings turn negative. Track closing balances separately from flows.",
  "action": "Đọc chi phí dự phòng cùng thu hồi và xóa nợ. Không cộng số dư cuối các năm.",
  "anchor": "Y2",
  "ratios": {},
  "id": "05",
  "layout": "wide",
  "filter": "Year",
  "options": [
   "Y1",
   "Y2",
   "Y3"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/capital-plan.csv",
  "formats": [
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Provision New NPL": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision New NPL]), 'Provision'[Year] = pick)",
   "Provision Cures": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision Cures]), 'Provision'[Year] = pick)",
   "Provision Writeoffs": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision Writeoffs]), 'Provision'[Year] = pick)",
   "Provision Closing NPL": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision Closing NPL]), 'Provision'[Year] = pick)",
   "Provision Provision cost": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision Provision cost]), 'Provision'[Year] = pick)",
   "Provision Retained": "VAR pick = SELECTEDVALUE('Provision'[Year], \"Y2\") RETURN CALCULATE(MAX('Provision'[Input Provision Retained]), 'Provision'[Year] = pick)"
  }
 },
 {
  "name": "Growth",
  "title": "Growth or fresh equity?",
  "vn": "Giảm tăng trưởng hay tăng vốn?",
  "scope": "ADVERSE   /   YEAR 3   /   VND BN",
  "src": "capital-plan",
  "dims": [
   "Growth"
  ],
  "metrics": [
   "CAR",
   "Tier 1",
   "CET1",
   "Headroom",
   "Equity needed"
  ],
  "rows": [
   [
    "00%",
    0.14193353311059798,
    0.10877149320419967,
    0.10073221080264856,
    26.80192760030562,
    0.0
   ],
   [
    "05%",
    0.12955907278021708,
    0.09964471700466898,
    0.09239275196817248,
    16.060830637706122,
    0.0
   ],
   [
    "10%",
    0.1184741461497622,
    0.09146976691549363,
    0.08492325073748913,
    4.245490035063125,
    0.0
   ],
   [
    "11%",
    0.11640232974612816,
    0.08994189797451907,
    0.08352724784806836,
    1.7489087865861248,
    0.0
   ],
   [
    "12%",
    0.11437680654519491,
    0.08844818354571073,
    0.082162456757957,
    -0.793153728563875,
    0.793153729
   ],
   [
    "15%",
    0.10856895343421057,
    0.08416527514743687,
    0.07824923192640082,
    -8.696415932760123,
    8.696415933
   ],
   [
    "20%",
    0.09973111543986928,
    0.07764808288021696,
    0.07229462044151337,
    -22.817209960779373,
    22.817209961
   ],
   [
    "25%",
    0.09185108869775346,
    0.07183720884311094,
    0.0669853591813794,
    -38.16921449125888,
    38.169214492
   ],
   [
    "30%",
    0.08482548548980691,
    0.06665627674734624,
    0.06225162008250728,
    -54.80475198181438,
    54.804751982
   ]
  ],
  "charts": [
   [
    "Capital ratios",
    0,
    1,
    2
   ],
   [
    "Upfront equity · VND bn",
    4
   ]
  ],
  "cards": [
   0,
   3,
   4
  ],
  "vi": "Kịch bản bất lợi đạt CAR 11,64% ở mức tăng trưởng 11%, nhưng chỉ 11,44% nếu tăng 12%. Muốn tăng 15% cần bổ sung 8.696.415.933 đồng.",
  "headline": "At 11% growth the adverse path clears the internal target. At 12% the year-three ratio falls short.",
  "action": "Chọn tốc độ tăng trưởng để đối chiếu vốn cần phát hành đầu kỳ với biên vốn cuối năm thứ ba.",
  "anchor": "15%",
  "ratios": {},
  "id": "06",
  "layout": "rail",
  "filter": "Growth",
  "options": [
   "00%",
   "05%",
   "10%",
   "11%",
   "12%",
   "15%",
   "20%",
   "25%",
   "30%"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/capital-plan.csv",
  "formats": [
   "0.00%",
   "0.00%",
   "0.00%",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Growth CAR": "VAR pick = SELECTEDVALUE('Growth'[Growth], \"15%\") RETURN CALCULATE(MAX('Growth'[Input Growth CAR]), 'Growth'[Growth] = pick)",
   "Growth Tier 1": "VAR pick = SELECTEDVALUE('Growth'[Growth], \"15%\") RETURN CALCULATE(MAX('Growth'[Input Growth Tier 1]), 'Growth'[Growth] = pick)",
   "Growth CET1": "VAR pick = SELECTEDVALUE('Growth'[Growth], \"15%\") RETURN CALCULATE(MAX('Growth'[Input Growth CET1]), 'Growth'[Growth] = pick)",
   "Growth Headroom": "VAR pick = SELECTEDVALUE('Growth'[Growth], \"15%\") RETURN CALCULATE(MAX('Growth'[Input Growth Headroom]), 'Growth'[Growth] = pick)",
   "Growth Equity needed": "VAR pick = SELECTEDVALUE('Growth'[Growth], \"15%\") RETURN CALCULATE(MAX('Growth'[Input Growth Equity needed]), 'Growth'[Growth] = pick)"
  }
 },
 {
  "name": "Reverse",
  "title": "Reverse stress threshold",
  "vn": "Ngưỡng chịu đựng nợ xấu",
  "scope": "BASE ASSUMPTIONS   /   15% GROWTH   /   VND BN",
  "src": "reverse",
  "dims": [
   "New NPL"
  ],
  "metrics": [
   "Minimum CAR",
   "Equity needed",
   "First breach year"
  ],
  "rows": [
   [
    "00%",
    0.13670546234392447,
    0.0,
    0
   ],
   [
    "01%",
    0.1338995586374971,
    0.0,
    0
   ],
   [
    "02%",
    0.1311596257377183,
    0.0,
    0
   ],
   [
    "03%",
    0.12831625732579388,
    0.0,
    0
   ],
   [
    "04%",
    0.12327518363218296,
    0.0,
    0
   ],
   [
    "05%",
    0.11658437138524348,
    0.0,
    0
   ],
   [
    "06%",
    0.10996928042127996,
    6.831722085,
    2
   ],
   [
    "07%",
    0.10226780092202446,
    17.217809077,
    2
   ],
   [
    "08%",
    0.09403554189022371,
    28.263808967,
    1
   ],
   [
    "09%",
    0.08484365812453606,
    40.360525595,
    1
   ],
   [
    "10%",
    0.0746928831471691,
    53.772083548,
    1
   ]
  ],
  "charts": [
   [
    "Minimum CAR",
    0
   ],
   [
    "Additional capital · VND bn",
    1
   ]
  ],
  "cards": [
   0,
   1,
   2
  ],
  "vi": "Khi tăng trưởng 15%, tỷ lệ phát sinh nợ xấu 5% vẫn giữ CAR tối thiểu 11,66%. Tại 6%, CAR xuống 11,00% và vi phạm lần đầu ở năm thứ hai.",
  "headline": "6% is the first failing grid point. A breach year of zero means no breach within the three-year horizon.",
  "action": "Đây là phép thử riêng với các giả định cơ sở. Không nội suy giữa hai điểm. Giá trị năm bằng 0 nghĩa là chưa vi phạm.",
  "anchor": "06%",
  "ratios": {},
  "id": "07",
  "layout": "trend",
  "filter": "New NPL",
  "options": [
   "00%",
   "01%",
   "02%",
   "03%",
   "04%",
   "05%",
   "06%",
   "07%",
   "08%",
   "09%",
   "10%"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/reverse.csv",
  "formats": [
   "0.00%",
   "#,0.00",
   "#,0"
  ],
  "dax": {
   "Reverse Minimum CAR": "VAR pick = SELECTEDVALUE('Reverse'[New NPL], \"06%\") RETURN CALCULATE(MAX('Reverse'[Input Reverse Minimum CAR]), 'Reverse'[New NPL] = pick)",
   "Reverse Equity needed": "VAR pick = SELECTEDVALUE('Reverse'[New NPL], \"06%\") RETURN CALCULATE(MAX('Reverse'[Input Reverse Equity needed]), 'Reverse'[New NPL] = pick)",
   "Reverse First breach year": "VAR pick = SELECTEDVALUE('Reverse'[New NPL], \"06%\") RETURN CALCULATE(MAX('Reverse'[Input Reverse First breach year]), 'Reverse'[New NPL] = pick)"
  }
 },
 {
  "name": "Mix",
  "title": "Property shock and funding",
  "vn": "Giá nhà và nhu cầu vốn",
  "scope": "ADVERSE   /   15% GROWTH   /   YEAR 3   /   VND BN",
  "src": "mix",
  "dims": [
   "Allocation"
  ],
  "metrics": [
   "CAR",
   "Tier 1",
   "Equity needed",
   "Total RWA"
  ],
  "rows": [
   [
    "SME 0%",
    0.1045581588082397,
    0.08105601033675792,
    14.661670602,
    1404.1269477998248
   ],
   [
    "SME 20%",
    0.10279747234554897,
    0.07969108366105598,
    17.427362541,
    1428.1764429136751
   ],
   [
    "Balanced 0%",
    0.10856895343421057,
    0.08416527514743687,
    8.696415933,
    1352.255164660375
   ],
   [
    "Balanced 20%",
    0.10583209232941224,
    0.08204359431107094,
    12.717951041,
    1387.225035164325
   ],
   [
    "Housing 0%",
    0.11349542249027453,
    0.08798439302905095,
    1.946258496,
    1293.558147081425
   ],
   [
    "Housing 20%",
    0.10938405723420308,
    0.0847971633713335,
    7.537597564,
    1342.178486800875
   ]
  ],
  "charts": [
   [
    "Year-three ratios",
    0,
    1
   ],
   [
    "Equity required · VND bn",
    2
   ]
  ],
  "cards": [
   0,
   2,
   3
  ],
  "vi": "Khi giá nhà giảm 20% trong kịch bản bất lợi ba năm, cả ba cơ cấu đều cần bổ sung vốn. Ưu tiên nhà ở cần 7,54 tỷ, cân bằng cần 12,72 tỷ và ưu tiên SME cần 17,43 tỷ.",
  "headline": "Housing-led growth needs the least funding under the 20% haircut, but still requires VND 7.54bn.",
  "action": "So sánh từng cơ cấu khi mức giảm giá chuyển từ 0% sang 20%. Đọc riêng kết quả tĩnh ở trang 01.",
  "anchor": "Housing 20%",
  "ratios": {},
  "id": "08",
  "layout": "wide",
  "filter": "Allocation",
  "options": [
   "SME 0%",
   "SME 20%",
   "Balanced 0%",
   "Balanced 20%",
   "Housing 0%",
   "Housing 20%"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/mix.csv",
  "formats": [
   "0.00%",
   "0.00%",
   "#,0.00",
   "#,0.00"
  ],
  "dax": {
   "Mix CAR": "VAR pick = SELECTEDVALUE('Mix'[Allocation], \"Housing 20%\") RETURN CALCULATE(MAX('Mix'[Input Mix CAR]), 'Mix'[Allocation] = pick)",
   "Mix Tier 1": "VAR pick = SELECTEDVALUE('Mix'[Allocation], \"Housing 20%\") RETURN CALCULATE(MAX('Mix'[Input Mix Tier 1]), 'Mix'[Allocation] = pick)",
   "Mix Equity needed": "VAR pick = SELECTEDVALUE('Mix'[Allocation], \"Housing 20%\") RETURN CALCULATE(MAX('Mix'[Input Mix Equity needed]), 'Mix'[Allocation] = pick)",
   "Mix Total RWA": "VAR pick = SELECTEDVALUE('Mix'[Allocation], \"Housing 20%\") RETURN CALCULATE(MAX('Mix'[Input Mix Total RWA]), 'Mix'[Allocation] = pick)"
  }
 },
 {
  "name": "Disclosures",
  "title": "Bank disclosures in context",
  "vn": "Đối chiếu công bố ngân hàng",
  "scope": "TT41   /   CONSOLIDATED   /   DEC 2025   /   VND BN",
  "src": "annual-bank-disclosures",
  "dims": [
   "Bank"
  ],
  "metrics": [
   "Published CAR",
   "Own funds",
   "Total RWA",
   "Credit RWA",
   "Credit share"
  ],
  "rows": [
   [
    "Techcombank",
    0.1461,
    181870.0,
    1244531.0,
    1095082.0,
    0.8799154058838229
   ],
   [
    "VIB",
    0.11359999999999999,
    55139.0,
    485277.0,
    430722.0,
    0.8875796709920314
   ],
   [
    "VPBank",
    0.1435,
    183614.0,
    1279650.0,
    1103008.0,
    0.8619606923768218
   ],
   [
    "VietinBank",
    0.0989,
    236195.285,
    2387733.8985,
    2208014.11,
    0.9247320697616672
   ]
  ],
  "charts": [
   [
    "Reported CAR",
    0
   ],
   [
    "Credit share of RWA",
    4
   ]
  ],
  "cards": [
   0,
   1,
   2
  ],
  "vi": "Số liệu công bố hợp nhất cuối 2025 được tách khỏi danh mục giả lập. Khác biệt về quy mô, cơ cấu tài sản và vốn cần được xem xét cùng CAR.",
  "headline": "Compare consolidated December 2025 disclosures under the same framework. The synthetic plan is a separate exercise.",
  "action": "Đọc số nguồn tại mục công bố. Không diễn giải mục tiêu nội bộ của danh mục mô phỏng như yêu cầu áp dụng cho các ngân hàng.",
  "anchor": "VIB",
  "ratios": {},
  "id": "09",
  "layout": "rail",
  "filter": "Bank",
  "options": [
   "Techcombank",
   "VIB",
   "VPBank",
   "VietinBank"
  ],
  "default": "All",
  "source": "https://github.com/susayold/basel-iii/blob/c2252de/annual-bank-disclosures.csv",
  "formats": [
   "0.00%",
   "#,0.00",
   "#,0.00",
   "#,0.00",
   "0.00%"
  ],
  "dax": {
   "Disclosures Published CAR": "VAR pick = SELECTEDVALUE('Disclosures'[Bank], \"VIB\") RETURN CALCULATE(MAX('Disclosures'[Input Disclosures Published CAR]), 'Disclosures'[Bank] = pick)",
   "Disclosures Own funds": "VAR pick = SELECTEDVALUE('Disclosures'[Bank], \"VIB\") RETURN CALCULATE(MAX('Disclosures'[Input Disclosures Own funds]), 'Disclosures'[Bank] = pick)",
   "Disclosures Total RWA": "VAR pick = SELECTEDVALUE('Disclosures'[Bank], \"VIB\") RETURN CALCULATE(MAX('Disclosures'[Input Disclosures Total RWA]), 'Disclosures'[Bank] = pick)",
   "Disclosures Credit RWA": "VAR pick = SELECTEDVALUE('Disclosures'[Bank], \"VIB\") RETURN CALCULATE(MAX('Disclosures'[Input Disclosures Credit RWA]), 'Disclosures'[Bank] = pick)",
   "Disclosures Credit share": "VAR pick = SELECTEDVALUE('Disclosures'[Bank], \"VIB\") RETURN CALCULATE(MAX('Disclosures'[Input Disclosures Credit share]), 'Disclosures'[Bank] = pick)"
  }
 }
]