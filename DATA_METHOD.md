# CityMETER · School — data and method

How `data/schools.json` and `data/learning.json` are built, what one row and one figure mean, and what the demo never
claims. Every number below is a snapshot of release 0.2.0: the schools as built for 0.1.0 (2026-11-05, from the research
master as it stood on 2026-11-01) and the learning-service layer of §14 (built 2026-11-06 from tabs 27–29 added to the
same master on 2026-11-06, read cell by cell that day). The page computes everything from the data at run time, so these
are fixtures, not constants.

## วิธีนับ — อ่านตัวเลขในหน้าอย่างไร

หน้าจอไม่มีคำเตือน (กติกาเดียวกับ CityMETER · Hotel ที่เจ้าของตั้งไว้ 1 พ.ย. 2569: งดข้อความเตือนบนจอ) ทุกบรรทัดที่มาท้ายหน้ามีลิงก์ “วิธีนับ” มาที่นี่ ขอบเขตของตัวเลขอยู่ตรงนี้ที่เดียว

- **นักเรียน** = จำนวนนักเรียนที่ CityMETER School บันทึกในปี 2569 (`student_count`) รวมต่อพื้นที่ ศูนย์พัฒนาเด็กเล็กนับเด็กที่ลงทะเบียน ไม่ใช่จำนวนที่นั่งที่รับได้ อัตราการเข้าเรียน หรือจำนวนเด็กในวัยเรียนของพื้นที่ สถานศึกษาที่ไม่ทราบจำนวนนักเรียนไม่นับเป็น 0 คน (แท่ง “ไม่ทราบ” ลายทแยง และ “—” ในช่องตัวเลข)
- **แห่ง** = สถานศึกษาหนึ่งรายการตามทะเบียน (หนึ่ง UUID ของ CityMETER School 2569) ยังไม่ได้ตรวจภาคสนามว่ายังเปิดสอนอยู่ ชุดข้อมูลเป็น research master ไม่ใช่สำมะโนโรงเรียน
- **ประเภท** = จัดกลุ่มเพื่ออ่านแผนที่ จากสังกัดตามทะเบียนและประเภทสถานศึกษาของชีต (โรงเรียนรัฐ สพฐ. · ท้องถิ่นและกรุงเทพฯ · เอกชน · นานาชาติ · อาชีวศึกษา · สกร. · ศูนย์พัฒนาเด็กเล็ก · รัฐอื่น) โรงเรียนนานาชาติ = โรงเรียนเอกชนที่มีระเบียน สช. ประเภทนานาชาติเชื่อมกับ UUID ไม่ใช่ชื่อที่มีคำว่า “นานาชาติ”
- **สังกัด** = หน่วยงานต้นสังกัดตามทะเบียน 2569 (`affiliation_type_id`) ไม่ได้บอกผู้รับใบอนุญาต ผู้บริหาร หรือคุณภาพ
- **ระดับชั้น** = ช่วงชั้นต่ำสุด–สูงสุดตามรหัสชั้นของทะเบียน ทะเบียน 2569 มีรหัสชั้นเฉพาะโรงเรียน สพฐ. สถานศึกษาอื่นอยู่ในกลุ่ม “ไม่ทราบระดับชั้น” (ตัวกรองมีตัวเลือกนี้ แท่งระดับชั้นมีแท่ง “ไม่ทราบ”) ตัวกรองระดับชั้นจึงแสดงเฉพาะที่ทราบว่าเปิดสอนระดับนั้น
- **ขนาด** = ช่วงจำนวนนักเรียนตาม SchoolSize ของ CityMETER production (ไม่ถึง 20 · 20–119 · 120–719 · 720–1,679 · 1,680–3,499 · 3,500 ขึ้นไป)
- **สัดส่วนของจังหวัด** = นักเรียน (หรือแห่ง) ในพื้นที่ ÷ ทั้งจังหวัดในตัวกรอง
- **ใกล้รถไฟฟ้า** = ห่างจุดอ้างอิงของสถานีที่เปิดแล้วไม่เกิน 500 ม. เป็นระยะตรง ไม่ใช่ระยะเดิน เวลาเดินทาง หรือเขตพื้นที่บริการ นับเฉพาะสถานศึกษาที่มีพิกัด (ตัวตั้งและตัวหารอยู่ในคำอธิบายของแต่ละแท่ง)
- **ค่าเรียนต่อปี** = ค่าเรียน (tuition) บาท/คน/ปี ตามประกาศของโรงเรียน สำหรับชั้นและปีการศึกษาที่ประกาศ ไม่รวมค่าธรรมเนียมอื่น ไม่ใช่ค่าใช้จ่ายทั้งปี ระดับราคา หรือระดับคุณภาพ แสดงรายโรงเรียนเท่านั้น ไม่รวมหรือเฉลี่ยข้ามโรงเรียน ประกาศที่ทีมวิจัยเก็บสำเนาไว้ในพื้นที่ส่วนตัวไม่มีลิงก์ (6 แห่ง) โรงเรียนที่ไม่มีค่าเรียนในชุดข้อมูลไม่ได้แปลว่าเรียนฟรี — ส่วนใหญ่ยังไม่ได้สำรวจ
- **ผลประเมินภายนอก** = ผลประเมินของ สมศ. (ONESQA) ที่ชีตเลือก ปีงบ 2564–2567 ข้อความตามต้นทาง พร้อมปี ไม่ใช่ระดับคุณภาพวันนี้หรืออันดับโรงเรียน
- **นักเรียนย้อนหลัง** = ผลรวมนักเรียนรายชั้นในข้อมูลโรงเรียนเอกชนของ สช. ภาคเรียน 1–2 ปีการศึกษา 2565–2567 ไม่ใช่ตัวเลขปี 2569 ภาคเรียนที่ไม่มีค่าแสดง “—”
- **นักเรียนตามเวลา** (0.7.0) = นักเรียนที่ CityMETER production รายงานต่อปี นับตามที่ตั้งโรงเรียน ทุกขนาด สองเส้นแยกกัน: สังกัด สพฐ. 2550–2569 (นิยามเดียวตลอด 20 ปี) และทุกสังกัด 2565–2569 (production เริ่มรายงานสังกัดอื่นปี 2565 จึงไม่ต่อกับเส้น สพฐ.) เทียบกับพื้นที่ที่ใหญ่กว่าในช่วงปีเดียวกัน (อำเภอ → จังหวัด → ประเทศ) ปีที่ไม่มีแถวโรงเรียนของพื้นที่ในคำตอบเป็น “ไม่มีข้อมูล” แสดงเฉพาะตัววัดนักเรียนและเมื่อไม่มีตัวกรองที่ตัดบางโรงเรียนออก (§15)
- **หลักสูตรและการรับรอง** = ตามที่ชีตสรุปจากหน้าโรงเรียน (โรงเรียนนานาชาติ)
- **ประกาศปิด** = โรงเรียนประกาศปิดเอง มีวันที่และลิงก์ประกาศ ยังอยู่ในชุดข้อมูลเหมือนทะเบียน
- **คู่เทียบ** = สถานศึกษาประเภทเดียวกัน ที่เปิดสอนระดับชั้นเดียวกันอย่างน้อยหนึ่งระดับ (เมื่อทราบระดับชั้นของโรงเรียน ไม่เช่นนั้นใช้ประเภทอย่างเดียว) ในระยะตรง 2 กม. เรียงใกล้ก่อน เป็นรายชื่อเริ่มต้นสำหรับเทียบ ไม่ใช่โรงเรียนแข่งขันที่ยืนยันแล้ว หรือเขตพื้นที่บริการ
- **อาคาร** = อาคารบนแผนที่ (CityMETER Building V4 หรือ OpenStreetMap ตามพื้นที่) ความสูง “สูงราว” เป็นค่าประมาณของชุดข้อมูล “สถานศึกษาในอาคารนี้” = หมุดของสถานศึกษาอยู่ในขอบอาคาร หมุดคือจุดในทะเบียน สมศ. หรือ สช. ไม่ใช่ทางเข้าหรือขอบเขตโรงเรียน
- **อาคารใกล้หมุด** = เมื่อหมุดไม่อยู่ในขอบอาคารใด มุมมองอาคาร 3 มิติเปิดที่อาคารบนแผนที่ที่ใกล้หมุดที่สุดภายใน 300 ม. (ไม่มีก็ขยายเป็น 800 ม.) โดยมีหมุดในภาพ เป็นการเลือกมุมกล้องเท่านั้น ไม่ได้ยืนยันว่าโรงเรียนอยู่ในอาคารนั้น
- **ภูมิประเทศ** = พื้นดินรอบหมุด (รัศมี 500 ม. ต้นไม้ 300 ม.) จาก SRTM 30 ม. (สำรวจปี 2543) และแผนที่ OSM ไม่ใช่การประเมินความเสี่ยง
- **สถานีที่กำลังสร้าง** = โครงการ ยังไม่ใช่บริการ
- **เรียนเสริม** (0.2.0) = สถานที่เรียนเสริมและพัฒนาทักษะตามแท็บ `27_LEARNING_SERVICES` ของ research master เดียวกัน: รหัสโรงเรียนนอกระบบของ สช. ที่ทีมวิจัยจัดว่าเป็นกวดวิชา ภาษา ศิลปะ หรือพัฒนาการเด็ก (3,494 รหัส ตรวจต้นทาง 31 ต.ค. 2569) และจุดบริการที่ผู้ให้บริการยืนยัน (1 แห่ง) หนึ่ง “แห่ง” = หนึ่งรายการในทะเบียน ยังไม่ได้ตรวจว่ายังเปิดสอนอยู่ และสถานที่จริงหนึ่งแห่งอาจมีหลายรหัส นับแยกจากสถานศึกษา 40,828 แห่ง ไม่บวกรวมกัน (ไม่มีรหัส สช. ซ้ำกับโรงเรียนในชุดหลัก) ไม่มีจำนวนผู้เรียนและราคาคอร์ส
- **บริการ** = ป้ายจากประเภทในทะเบียน สช. และชื่อที่ลงทะเบียน เป็นการจัดกลุ่มเบื้องต้นของทีมวิจัย หนึ่งแห่งมีได้หลายบริการ ตัวเลขรายบริการจึงรวมกันได้มากกว่ายอดรวม ส่วนยอดรวมนับแต่ละแห่งครั้งเดียว
- **หมุดเรียนเสริม** (วงแหวนสี) = จุดในทะเบียน สช. (ค่าดิบตามต้นทาง) แสดงเฉพาะเมื่อจุดอยู่ในเขต/อำเภอที่ทะเบียนระบุ (680 แห่ง) ที่เหลือนับในเขต/อำเภอตามทะเบียนโดยไม่มีหมุด: ไม่มีพิกัด 2,588 · จุดอยู่นอกเขตที่ระบุ 158 · นอกจังหวัด 64 · ค่าใช้ไม่ได้ 5 “ใกล้รถไฟฟ้า” ของเรียนเสริมจึงคิดจากแห่งที่มีหมุดเท่านั้น (ตัวตั้งและตัวหารอยู่ในคำอธิบายแท่ง)
- **เรียนเสริมรอบโรงเรียน** = แห่งที่มีหมุดในระยะตรง 1 กม. จากหมุดของโรงเรียน เรียงใกล้ก่อน (ไม่รวมแห่งที่ไม่มีหมุด) คู่กับจำนวนทั้งหมดในเขต/อำเภอเดียวกันตามทะเบียน · **โรงเรียนรอบ ๆ** ในหน้าเรียนเสริม = สถานศึกษาที่มีหมุดในระยะตรง 1 กม.
- ไม่รวม: รหัส สช. ที่ทีมวิจัยพักไว้ตรวจ (277) และรหัสนอกหมวดเรียนเสริมรอบนี้ (4,456 เช่น ตาดีกา ปอเนาะ สอนศาสนา วิชาชีพ กีฬา)

## 1. Sources

| Input | What it is | Published here? |
|---|---|---|
| Research master “CityMETER School Thailand — Research Master 2026-10-31” (registry `research.TH.school`, Google Sheets, last modified 2026-11-01T21:09:22Z) | The CityMETER School 2026 baseline curated by the research team from the production school layer (`https://landometer.com/v3/citymeter?d=school`, source code theshifters/landometer) and public sources: OPEC (สช.) school profiles and private-school statistics, the ONESQA open-data catalogue, schools' own fee pages | Only the fields of §2–7 of the rows, each tab bound by a hash (`meta.tabs`); never the sheet, its cells or its address |
| Tabs read | `02_SCHOOLS` (35,252) · `03_CHILD_CENTERS` (5,576) · `99_SOURCE_2026` (40,828 source records) · `01_AFFILIATIONS` (16) · `15_RESEARCH_COVERAGE` (OPEC links) · `16_ENROLMENT` (OPEC semester snapshots) · `20_SCHOOL_FEES` (per-grade tuition) · `10_SOURCES` | — |
| CityMETER production base info (public read-only API, `base/info/lv0` and `lv1/{province}`) | Province and district codes, Thai names, areaSqm | Receipts only (`data/boundary-receipts.json`, 78 responses read 2026-11-05, every body byte-identical to the CityMETER · Hotel read of 2026-11-01) |
| CityMETER production school answers (`school/info/lv0` and `school/info/lv1/{province}`, read 2026-12-13, 78 responses) | Students per year by affiliation and size class for the country, each province and each district (§15) | Per-area totals only (`data/trend/`); the raw answers stay outside the repository, their bytes and SHA-256 in `data/trend/students-receipts.json` |
| English district names | OpenGISData-Thailand `districts.geojson` @ `fafcea1` (CC BY 4.0, DOPA-credited; SHA-256 in `data/area-index.json → metadata.englishNames`), joined by production district code; read on the English page and in search, never as a boundary | Yes (the names, in `data/area-index.json`) |
| District outlines | `data/frames/{CODE}.json` (production SUBDISTRICT geometry dissolved to districts, from montri-th/pharmacy, as in Hotel) | Yes (display geometry) |
| CityMETER · Transit | Rail stations (montri-th/transit @5f5232d0, `data/transit.json` SHA-256 0916636a…, release `transit-data-2026-10-31-r1`) | The stations the page draws or names (`stations`) |
| Building units | `data/building-units/` copied from CityMETER · Hotel (montri-th/hotel @177e592f) by `scripts/adapt-building-units.py` (§10) | Yes |
| Tabs 27–29 of the same master (read 2026-11-06) | `27_LEARNING_SERVICES` (the list the research team publishes, 3,495 records) · `28_OPEC_NONFORMAL` (the OPEC nonformal-school register checked at source 2026-10-31: 8,227 codes and their classification) · `29_LEARNING_LINKS` (provider records, cross-dataset links) | The fields of §14 only (`data/learning.json`, tabs bound by a hash in `meta.tabs`) |

The workbook is 35 MB, too large for a Drive export: every tab was read from the sheet's own HTML view in the owner's
browser (`scripts/export-sheet-tabs.js`, decoded by `scripts/decode-sheet-payload.py`), and the SHA-256 of each tab's
rows as canonical JSON is recorded in `meta.tabs` so a later read can be compared tab by tab. The tab files stay
outside the repository.

## 2. One row, three measures

One row = one CityMETER school UUID of the 2026 baseline (`source_school_id`): a row of `02_SCHOOLS` or of
`03_CHILD_CENTERS`. 40,828 rows, one per record of `99_SOURCE_2026`; nothing is merged, split, moved or re-labelled; the
one school with an official closure notice stays in (§6). A row is a roster record, not a field-verified campus.

| Measure | Definition | Unit | Scale |
|---|---|---|---|
| `students` (default) | Σ `student_count` (CityMETER 2026, positive values only; the source's raw zeros and blanks are unknown) | คน | LI `li.supply` |
| `count` | records | แห่ง | LDS `count` |
| `learning` (0.2.0) | learning-service records of `data/learning.json` (§14) — a different set of rows, never added to the schools | แห่ง | LDS `count` |

10,134,747 students are recorded for 40,338 rows; 490 rows have no known count. A record with unknown students adds
nothing to a student total and is counted apart (`studentsUnknown`): a bar “ไม่ทราบ”, a hollow map symbol, “—” in a
tile, and a district whose records all have unknown students is `no_data` (hatch) under the student measure.
Teachers (33,601 rows) and classrooms (28,435) follow the same rule and are shown per school only.

Students are a recorded total, never a capacity, a demand, an enrolment rate, a per-child ratio or a density: no figure
is divided by the district's area or population.

## 3. District membership (build time, never re-assigned on screen)

`row.admin` says how a row's district was matched, the first that applies:

| Method | Rule | Rows |
|---|---|---|
| `source` | the production district the source lists the school under (`99_SOURCE_2026.district_id` → production code) | 40,828 |
| `name` | the row's district name is a production district of its province | 0 |
| `province` | province only | 0 |

Every row sits in its own province's district as the source lists it. The sheet's point is never used to re-assign a row;
where the point lies in another district (52 rows) or another province (10) it is kept as the sheet's point and counted
for the research team (`meta.checks`, `meta.pointProvinceDisagreeSample`), and one point lies outside every frame.

## 4. Points

A row carries the sheet's point where `coordinate_status` says it passed the sheet's extent check: the ONESQA (สมศ.)
registry point (29,880 rows) or the OPEC (สช.) registry point (3,198) — `row.coordRole` names which, in the source
details. 33,078 rows (81%) have a point, 6 decimals. A point is a registry point, not an entrance, a gate or the school's
site; a row without one counts in its district, lists, ranks and charts, never as a pin. Rows without a point are
mostly child development centres (3,934 of 5,576).

**Corrected points (0.7.15, read 26 December 2026).** Two island schools stand on the point the Office of the Basic Education
Commission publishes for them (info.bopp.go.th, checked 28 November 2026) instead of their former register point: บ้านเกาะมุกด์
(540 m) and บ้านเกาะเต่า (854 m; the former point stood outside every district outline). `scripts/point-review.json` names both points and
`scripts/apply-points.py` writes them; `meta.points.review` keeps the former ones.

## 5. Groups, affiliations, levels, sizes

Groups (`groups`, presentation only; DATAVIZ-05 series by stable id, `js/cues.js#GROUP_SERIES`):

| Group | Rule | Rows | Students |
|---|---|---|---|
| public · โรงเรียนรัฐ สพฐ. | affiliation 111 | 28,767 | 6,165,852 |
| local · ท้องถิ่นและกรุงเทพฯ | affiliations 102 (อปท.), 109 (กรุงเทพมหานคร), 110 (เมืองพัทยา), schools | 1,360 | 650,449 |
| private · เอกชน | affiliation 113 | 3,526 | 1,829,798 |
| international · นานาชาติ | affiliation 113 with an accepted OPEC record of type นานาชาติ (`15_RESEARCH_COVERAGE.accepted_cm_ids`) or a linked `16_ENROLMENT` snapshot of a โรงเรียนเอกชนนานาชาติ (4 rows by the second rule only) | 157 | 61,945 |
| vocational · อาชีวศึกษา | institution category อาชีวศึกษา | 717 | 760,615 |
| nonformal · สกร. | institution category ส่งเสริมการเรียนรู้ | 406 | 385,075 |
| childcare · ศพด. | `03_CHILD_CENTERS` | 5,576 | 183,790 |
| other · รัฐอื่น | every other public affiliation | 319 | 97,223 |

A school named “นานาชาติ” without an OPEC link stays private: a group is never read from a name. Affiliations
(`affiliations`, 16) are the source's own codes and names with a short form; their counts reconcile with
`01_AFFILIATIONS` at build time (the build stops otherwise).

Levels come from the source's grade codes (1–3 อ.1–อ.3 · 4–9 ป.1–ป.6 · 10–15 ม.1–ม.6 · 16–18 ปวช.1–3): a school teaches a
level when its lowest–highest range meets the level's range (`js/model.js#levelsOf`). The 2026 source carries grade
codes for สพฐ. schools only (28,409 rows); every other row has none (code 0, “ยังไม่ทราบ”) and sits in “ไม่ทราบระดับชั้น”.
The grades of `02_SCHOOLS` and the codes of `99_SOURCE_2026` agree for every row (the build stops otherwise).

Sizes are CityMETER production's SchoolSize bands of the recorded students (§วิธีนับ); unknown students are in no band.

## 6. Tuition, assessment, history, closure (per school only)

- **Tuition** (86 schools; 74 international, 11 private, 1 university demonstration school): `02_SCHOOLS`
  `tuition_annual_min`–`tuition_annual_max` with `tuition_period` = บาท/คน/ปี ค่าเรียนเท่านั้น, the grades and the academic
  year the school published, and the source page; the per-grade tuition rows of `20_SCHOOL_FEES` for the same school and
  academic year (fee component tuition, annual amount; 700 items, at most 24 shown). The academic year is shown as the
  school wrote it. A source the research team holds as a private copy (5 Drive files, 1 http page) is not linked. 48 more
  schools have fee evidence the sheet has not resolved to an annual tuition: a link in the source details only.
  Never summed or averaged across schools, never a price level.
- **External assessment** (33,067 schools): `evaluation_result` verbatim (lines split at “ | ”), `evaluation_year_be`
  (2564–2567), authority ONESQA, and the ONESQA open-data catalogue page of the resource (never the CSV download).
- **History** (3,248 private and international schools): `16_ENROLMENT`, the reported grade sum of the OPEC private-school
  snapshots of semesters 1–2 of B.E. 2565–2567 for the school's source id; a semester without a value is “—”.
- **Programmes** (149 schools): `curriculum_summary` and `accreditation_summary` as written, one chip per item.
- **Closure** (1 school): `operating_status` with the school's own announcement (date and link); the row stays.

## 6s. Subdistricts (แขวง/ตำบล)

A district opens into its subdistricts: `at=BKK/S/103902`. The codes, the names and the outlines are those CityMETER · Administrative Area publishes (`../administrativearea/data/subdistricts/<CODE>.json`, format `citymeter-subdistricts/1`), read by relative URL one province at a time and never copied here. They are frames for navigation and counting, not an official boundary certificate.

- **Where a record stands.** A record stands where its own point stands; one whose point lies in another district than the one it is counted in stays with its district. Nothing is placed by the name of a place or by an address, and no record is moved to another district.
- **This release.** 33,022 of 40,828 records stand in a subdistrict (80.9%). The others: 7,750 have no usable point; 4 lie outside every outline of their province; 52 have a point in another district than the one they are counted in.
- **The sum.** The subdistricts of a district plus “ไม่ระบุแขวง/ตำบล” are the figure the page shows for the district, in each measure the level opens for (`tests/sublevel.test.js`).
- **Not known is not zero.** A subdistrict without a record reads as none only when every record of the district has a place; otherwise it is hatched, because one of them may stand there. Records whose value nobody recorded add nothing and are named apart.
- **Measures.** It opens by students and by schools; by learning services the page stays at districts, because 680 of those 3,495 records have a usable point (19%).
- **Colours and figures.** The page's own scale over the subdistricts of the open district (`js/sublevel.js` gives `buildAreaModel` and the district panel an index of subdistricts). No figure per square kilometre.

## 7. Context from the same registry (straight lines, build time)

Rail: for every row with a point, the nearest operating station of CityMETER · Transit and the nearest station under
construction, straight line from the sheet's point to the station's reference point, within 2,000 m (`rail`, `railM`,
`rail2`, `rail2M`). The page draws every operating station (195) as a quiet clickable ring and names the stations under
construction a school is nearest to (98) in words only (“กำลังสร้าง”). A station's panel lists the records whose points
lie within 500 m of its reference point, computed on the page.

Never: walking time, travel time, a school zone (เขตพื้นที่บริการ), a catchment or a population ratio.

## 8. What the page computes

- **First Aha** (`js/area-insight.js`, unchanged from Hotel): the province holding the most of the measure placed at
  district level, its top districts (≤ 3, never through a tie, never every district that holds the measure), the share
  of the province's whole total in the selection, the rail comparison as two bars (focus vs the rest of the province,
  rows with a point, both bases stated; hidden when nothing is within 500 m) and the district(s) with the most outside
  that province. Snapshot (students, no filter): **12% of Bangkok's recorded students (106,163 of 916,683) are in
  Lat Krabang, Sai Mai and Bang Kapi**; within 500 m of an operating station: 1% of theirs (620 of 79,083 with a point)
  against 17% in the rest of Bangkok (112,216 of 648,859); the district with the most students in the country is
  Mueang Nakhon Ratchasima (93,597), more than any Bangkok district. Records: Nakhon Ratchasima holds the most schools
  (1,786); its top three districts hold 21% (382).
- **Ramps** (`js/scales.js#buildRamp`): the 41 LDS samples by rank of the measured nonzero values of the areas being read.
- **Comparison set** (`js/profile-model.js#compsetOf`): same group; a shared level when the school's grades are known
  (otherwise the group alone); straight line ≤ 2 km; nearest first; ten shown; every record round the school (any group)
  stated beside it. Reads every row, so it does not move with the filters.
- **Station radius**: 500 m, straight line; a record near two stations is listed at both (the station ranking counts each
  record at its nearest station only).
- **Importance of a label** (`js/model.js#importanceScores`): the mean of the national percentiles of recorded students and
  published tuition (the middle of min–max); a missing value is never guessed; ranking only, never shown.

## 9. Colour and categorical rules

The district and province fills use LI `li.supply` (students) and LDS `count` (records), all 41 samples, the same HEX on
both themes (owner standing rule always use all 41 LDS colour samples). EVID-05: measured (a sample) ·
measured_zero (no record under the filters: sample 0 + the zero outline; every district holds at least one record
without filters) · no_data (students only: records with no known count → hatch). Groups bind to LDS series by stable id
with their shape cue (circle สพฐ. · square เอกชน · triangle นานาชาติ · diamond ท้องถิ่น · cross อาชีวะ · hexagon สกร. ·
plus ศพด. · dash รัฐอื่น); no star (it would read as a rating). Learning records (§14) take series 8 with its ring, the one
free slot; their service bars use that series fill. Ordinal bars (sizes, levels, stations, affiliations) use one neutral
foundation fill.

## 10. Map: symbols, names, terrain, buildings

- Symbols: one per row with a point, never clustered; the symbol's area grows with the recorded students (k(zoom) ·
  √(students / 400), capped at 4,000; unknown = a hollow shape at the 200-student size); the legend key shows
  100 · 500 · 2,000 คน and the hollow mark.
- Names near the middle of the view (`js/labels.js`): from zoom 12.5, ranked by importance (§8), at most 9 (phone 5); the
  label drops the leading type word the cue already says (โรงเรียน · รร. · ศพด.); a place inside a school's name stays.
- Terrain (`js/shell/terrain.js`): as in Hotel — at hilly sites only, ground facts, never a risk.
- Buildings per area: the units of the CityMETER · Hotel build (the owner's rule of 2026-11-01, point 3: per อปท., เขต in
  Bangkok; CityMETER Building V4 where its building count is ≥ 1.15 × the OpenStreetMap count of the unit, else OSM),
  copied unchanged by `scripts/adapt-building-units.py` without the per-unit hotel counts. The Hotel build evaluated
  every อปท. holding a hotel with a point (3,947 units, every Bangkok เขต); a school in any other อปท. stands among
  OpenStreetMap buildings. The building panel says “สูงราว” and heads its list “สถานศึกษาในอาคารนี้”.

## 11. Not published

Official school codes and record ids of the source (`official_school_code`, `school_record_id`), identity statuses,
official code periods, source names, review notes, count notes, classification notes, coordinate source URLs and
extent checks, the supplemental enrolment columns, `05_REVIEW_QUEUE`, `04_SOURCE_CROSSWALK`, `14_EXTERNAL_CANDIDATES`,
the 99_SOURCE_2026 raw records, internal sheet, Drive and API URLs (`meta.excludedFields`). Source links are public
https pages only: OPEC school profiles (their address carries the school's public OPEC code), the ONESQA open-data
catalogue and schools' own fee pages. No logos are published: the logo libraries of the master (tabs 24–26) are Drive
files outside this release. The learning layer's own exclusions are listed in §14.

## 12. Research follow-ups (reported, not patched in `data/`)

- Grade codes exist for สพฐ. schools only: the level filter and the comparison rule cannot read the levels of private,
  international, local, vocational and other schools until the sheet records them.
- 52 sheet points lie in another district and 10 in another province than the source's district; one lies outside every
  frame (`meta.checks`, sample ids in `meta.pointProvinceDisagreeSample`).
- 6 tuition sources are private copies (Drive) or http pages: a public https announcement would let the page link them.
- 7,750 rows have no accepted point (child development centres above all).
- Building units were evaluated for hotel-holding อปท. only; evaluating the others would extend CityMETER Building V4 to
  every school.
- Learning services: 222 registry points lie outside the district the register lists (158 in another district, 64 in
  another province), 5 are malformed or outside Thailand and 2,588 records have none; 277 codes are held for review.
  Course prices are not yet recorded (the sheet's README asks for them per course or session, apart from annual tuition).
- Re-read 2026-11-06: tabs 01, 02, 03, 10, 15, 16, 20 and 99 hold the same values as the 5 Nov read; 97 multi-URL cells
  now render their line breaks differently in the sheet's HTML view and one name lost a trailing non-breaking space —
  `data/schools.json` is unchanged.

## 13. Rebuild

```sh
# 1. Read the tabs (owner's browser, signed in, on the sheet's page): scripts/export-sheet-tabs.js, then
python3 -I scripts/decode-sheet-payload.py <payload> <tabs dir>          # one <tab>.json per tab, internal
# 2. Production base info with receipts
python3 -I scripts/fetch-base.py --out <api dir>
# 3. The dataset (stops on any reconciliation failure)
python3 -I scripts/build-data.py --tabs <tabs dir> --api <api dir> --index data/area-index.json --frames data/frames \
  --transit <montri-th/transit checkout> --out .
python3 -I scripts/build-receipts.py --api <api dir> --out .
# 4. Building units from a montri-th/hotel checkout
python3 -I scripts/adapt-building-units.py --hotel <montri-th/hotel checkout> --commit <hotel commit> --out data/building-units
# 5. Learning services (0.2.0): tabs 27–29 of the same read, 02_SCHOOLS of the schools' read (overlap check)
python3 -I scripts/build-learning.py --tabs <tabs dir> --base-tabs <schools' tabs dir> --index data/area-index.json \
  --frames data/frames --transit <montri-th/transit checkout> --schools data/schools.json --out .
# 6. Students over time (0.7.0, §15): production's school answers and the hub's area crosswalk (TS-04)
CITYMETER_API_BASE=<production api base> python3 -I scripts/build-trend.py --fetch --crosswalk <hub>/.cache/crosswalk
python3 -I scripts/build-trend.py --check --crosswalk <hub>/.cache/crosswalk
npm test
```

## 14. Learning services — เรียนเสริม (0.2.0)

`scripts/build-learning.py` builds `data/learning.json` from tabs 27–29 (read 2026-11-06, the same browser read as §1;
SHA-256 of each tab in `meta.tabs`) and stops on any failure:

- **Rows**: the records of `27_LEARNING_SERVICES` (3,495) = the codes of `28_OPEC_NONFORMAL` the research team classed
  `เข้าเกณฑ์เบื้องต้น` (3,494) + the provider-confirmed records of `29_LEARNING_LINKS` (1, Little Pea Kids Commons). 27 and
  28 agree on name, province, district, subdistrict and services for every code, and the list's own summary (codes,
  services, held, outside, providers, total) equals what the rows say. Not included: 277 codes held for review and
  4,456 outside the learning categories of this round. One row is a licence record, not a place verified to teach today.
- **Separate from the schools**: no code of the layer is an `official_school_code` of `02_SCHOOLS` (checked); the
  measure `learning` reads these rows only, and nothing adds them to the 40,828 school records.
- **Services**: `บริการที่พบ` of 28 — กวดวิชา 1,880 · ภาษา 1,287 · ศิลปะ 553 · พัฒนาการเด็ก 8 (a record may carry several,
  bitmask `svc`). The register's main and secondary OPEC types are kept as written (`type`, e.g. กวดวิชา · วิชาชีพ) and the
  research team's evidence for the label (`ev`: ประเภท สช. · ชื่อในทะเบียน สช. · both · the provider).
- **District**: the DOPA district code of the register (`รหัสจังหวัด / อำเภอ / ตำบล`), a production district of the area
  index whose name matches (every code checked); the provider record by its district name. 350 districts in 76 provinces.
- **Points**: the OPEC registry point (raw in the source) is published only where it lies inside the listed district's
  outline (`data/frames`, build time): 680 records (`pt` = pin). Not published: no point 2,588 · in another district of
  the province 158 · in another province 64 · malformed or outside Thailand 5. A record without a pin counts in its
  district, lists and ranks.
- **Rail**: the nearest operating station of CityMETER · Transit within 2,000 m of a published point (the commit of
  `data/schools.json`).
- **Keys**: `L` + the first 12 hex of SHA-256 of `opec:<code>` (or `provider:<id>`); the OPEC code itself is not a field —
  the public OPEC profile page (`school.opec.go.th/school/<code>`) is the source link, as for the schools.
- **Page**: the third measure on the switch (records, LDS `count`, all 41 samples); the same Aha contract as §8 —
  snapshot: **22% of Bangkok's learning records (207 of 960) are in Pathum Wan, Khlong Toei and Prawet**; with a pin, 68%
  of theirs (39 of 57) lie within 500 m of an operating station against 34% (88 of 262) in the rest of Bangkok; Mueang
  Chiang Mai holds 95, more than any Bangkok district. Panels: overview, district, station, building and one record
  (services, OPEC type, district, rail, the schools with a pin within 1 km); the school, district and station panels of
  the school measures show the district's learning records by service and, round a school, those with a pin within 1 km.
  Symbols: one filled ring (LDS series 8) per record with a pin at the 200-student size (no student count); no star.
- **Not copied** (`meta.excludedFields`): the OPEC code as a field, addresses, raw points that failed the check,
  administrative codes, PDC codes, review groups and reasons, Playground ids and links, the held and outside codes.

## 15. Students over time — นักเรียนตามเวลา (0.7.0)

Time-series plan TS-10 in the hub's `docs/time-series`: the first demo to show the trend panel of citymeter-shell 0.7.0
(`js/shell/trend.js`, `trend.css`), on the owner's approval of the plan and of TS-10 as its first pilot.

- **Source**: CityMETER production's school answers, read 2026-12-13 with GET only — `school/info/lv0` (the country and
  the 77 provinces) and `school/info/lv1/{province}` for each province (its districts). Each row is one year, one
  affiliation (`typeId`) and one size class with its `totalStudent`. The country answer is byte-identical to the one read
  on 2026-12-12 for the plan. `scripts/build-trend.py` keeps the raw answers in `.cache/` (about 217 MB, not committed)
  and writes `data/trend/students-receipts.json`: the bytes, SHA-256 and time of every answer.
- **Two files, never joined**: `students-obec.json` — students in OBEC schools (`typeId` 111), 2007–2026 (2550–2569), one
  definition for twenty years; `students-all.json` — students in every affiliation production reports (`typeId`
  101–116), 2022–2026. Before 2022 production reports OBEC schools only, so the national count of every affiliation
  starts at 10.9 million in 2022 against 6.6 million OBEC students: a change of definition, which is why the two are two
  lines and never one. Every size class is summed (XS · S · M · L · XL · Many · Unknown).
- **Areas**: the country (`TH`), the 77 provinces and the 928 districts of `data/area-index.json`, addressed as the shell
  does (`KKN`, `KKN/D/4018`). Production keys its answers by area UUID; the hub's crosswalk (TS-04) turns them into
  addresses by code, never by a name, and every district of the area index is placed.
- **Location, not residence**: a student counts where the school stands.
- **Missing is never 0**: a year in which production has no school row for an area is `no_data` with no number —
  Bueng Kan and its districts in 2013–2014, and three Bangkok districts (1018, 1031, 1043) that have no OBEC school in any
  year; those three show the line of every affiliation alone.
- **Checks that stop the build**: in every year of both files the districts of a province add up to the province and the
  provinces to the country; the national OBEC count is 8,001,104 in 2007 and 6,165,852 in 2026 (the plan's acceptance,
  read from production on 2026-12-12). `tests/trend-view.test.js` repeats the sums on the committed files.
- **Page**: on the students measure, in the overview (the country, or the province of the province filter) and on a
  district, under “นักเรียนตามเวลา”: the OBEC sentence (the figure, the first year of the range, the larger area over the
  same years, the direction word with its counts), the line against the larger area as an index (first year = 100), the
  badge, the table behind “ดูเป็นตาราง” and the range chips (1 · 5 · 10 years and all; ten years by default), then every
  affiliation since 2565 as its own line. The direction rule is the plan's §4.4, the same in every demo: the latest year
  against the first year of the range, every year measured; ±2 % is ทรงตัว; ต่อเนื่อง · เป็นส่วนใหญ่ · ขึ้นลงสลับ with
  their counts. Nothing is drawn after the last measured year. Not shown with a filter that narrows the schools (a
  group, an affiliation, a level, a size, a search): the files count every school, so the panel would set two scopes
  side by side. The section names its source in the view's one provenance line (“ทะเบียนนักเรียน CityMETER production
  อ่าน …”). `t` in the address (a year) is kept and marked on the chart.
- **Not claimed**: a trend is what production reports, not a forecast and not a reason a school opens or closes; the
  readings never say why a count changed.
- **Not yet**: subdistricts (the page opens provinces and districts only) and the private-school semester history of
  OPEC as a series of its own (the plan's TS-10 step 5) — each per school already reads in the school panel.

## Names, links, buildings and people round a point (release 0.7.17)

- **A name typed.** The list under the search box is made in the browser from the data of this page (`js/find.js`) and from the names of provinces, districts and subdistricts of CityMETER · Administrative Area (`data/market/names.json`). A name written another way, on the other keyboard layout or with a word one or two keys off is still found; a guess stands apart under its own heading. A press opens the view the name means, and nothing in the data changes.
- **The building of a pin.** While nothing is open, a close view colours the building each point stands in, else the nearest one within 25 m. Footprints are OpenStreetMap, or CityMETER Building V4 where the unit rules say so. It does not confirm that the place occupies that building. CityMETER’s buildings are waited for 2.5 seconds at most; until they come, or when the service does not answer, OpenStreetMap’s are drawn in their place.
- **People round a point.** About how many people live within a distance of a point comes from CityMETER · Resident: the registered people of November 2026, shared over the buildings that should be homes, in squares of about 180 m. It is an estimate, rounded to two figures. It says nothing about who passes by, who buys, or tenants and workers registered elsewhere.
- **Kept places.** A place kept with «เก็บ» stays in the reader's own browser; which place it is, is never sent.

## Counting the use of the page (release 0.7.18)

When the page is left, one line of numbers goes to citymeter.pages.dev itself: which page, its language, a small or a wide screen, opened from another page of the site, by a link or by itself, first time, again or often, the seconds it was on screen, and how many times something was opened, found by typing, shared, kept, compared or followed (`js/shell/tally.js` holds the whole list). There is no name of a place in it, no words typed, no address, no code for a reader or a device, and no cookie; nothing ties one line to another. The lines are kept for up to three months, and totals after that. A line under the answer says so and turns it off for that browser; a browser that asks not to be tracked is not counted, and neither is a copy of the page on another site.

## How the published page receives the register (release 0.7.20)

- **The whole country first.** Every record with what a view of the country needs: its name, its area, its figures, and its point rounded to two decimals of a degree (about 1 km). Counts, lists, searches and shared links read this file alone.
- **The rest by province.** The exact point and what only the record's own panel says (its sources and links) come when a reader opens a record, a province or a district, or moves the map close enough for a kilometre to be seen (zoom 9). A record opens on its exact point; subdistricts are counted on exact points.
- **Nothing is dropped.** The file in this repository is whole. Where the site is put together it is divided and proved to make the same register again; a part of another release is never mixed in.
