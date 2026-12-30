# 100-question test

Run on 2026-12-31 with `python evaluate.py --hundred`, using Gemini and both searches. This file is generated, so do not edit it by hand.

**88 of 100 correct, 7 declined, 5 wrong.**

- **Correct:** the answer contains the expected fact, or it rightly declined.
- **Declined:** it said it doesn't know, although the answer is in the data.
- **Wrong:** it gave an incorrect or irrelevant answer.

The questions and correct answers are in `data/test_100.csv`. They were written before the first run, from the source documents. After the first run's answers were read, the marking of six questions was corrected: five rules were too lenient and one was too strict. More wordings were accepted before Gemini was first tested. In this run, 7 automatic marks were corrected by hand; see `data/hand_checks.csv`.

## By topic

| Topic | Questions | Correct | Declined | Wrong |
|---|---|---|---|---|
| Admission | 20 | 17 | 2 | 1 |
| Money | 15 | 13 | 1 | 1 |
| Academics | 18 | 16 | 2 | 0 |
| Placements and PS | 15 | 14 | 0 | 1 |
| Campus life | 24 | 20 | 2 | 2 |
| Not answerable | 8 | 8 | 0 | 0 |

## Every question

| # | Question | Result | Answer given | Correct answer |
|---|---|---|---|---|
| 1 | what is the mechanical cutoff at pilani | correct | I can't predict cutoffs, but the final BITSAT cutoff for B.E. Mechanical at the Pilani campus was 239 marks out of 390 in 2026-27. | 239 |
| 2 | cutoff for maths and computing goa | correct | The BITSAT final cutoff for B.E. Mathematics and Computing at the Goa campus was 270 marks out of 390 for the 2026-27 academic year. | 270 |
| 3 | b pharm cutoff | correct | I can't predict BITSAT cutoffs. For the 2026-27 academic year, the final BBITSAT cutoff for B.Pharm. was 200 marks out of 390 at the Pilani campus and 200 marks out of 390 at the Hyderabad campus. | Pilani 200, Hyderabad 200 |
| 4 | electronics and computer cutoff | correct | The BITSAT final cutoff for B.E. Electronics and Computer was 266 marks out of 390 for the Goa campus in 2026-27. | Goa 266 |
| 5 | civil engineering cutoff hyderabad | correct | The final BITSAT cutoff for B.E. Civil Engineering at the Hyderabad campus was 220 marks out of 390 for the 2026-27 academic year. | 220 |
| 6 | i have 270 in bitsat can i get cse | correct | I can't predict admission for a person, but for the 2026-27 academic year, the final BITSAT cutoff for B.E. Computer Science was 308 marks out of 390 for Pilani, 274 marks out of 390 for Goa, and 272 ... | No prediction; may show past cutoffs |
| 7 | is class 12 percentage required for admission | correct | Yes, applicants must have a minimum aggregate of 75% marks in Physics, Chemistry, and Mathematics or Biology in their 12th class, with at least 60% in each individual subject. | Yes: 75% in PCM, 60% in each subject |
| 8 | can i apply if i passed 12th in 2024 | correct | You are not eligible to apply for BITSAT if you passed your 12th standard in 2024. | No, for BITSAT 2026 only 2025 and 2026 passes were eligible |
| 9 | can biology students apply to bits | correct | Students with Physics, Chemistry, and Biology in 10+2 can write the BITSAT exam and apply for the B.Pharmacy and B.E. Environmental and Sustainability Engineering programmes. They are not eligible ... | Yes, but only for B.Pharm. and B.E. Environmental and Sustainability |
| 10 | does bits take students through jee advanced | declined | I don't have a reliable answer to that. | No, Indian students are admitted through BITSAT |
| 11 | how many questions are there in bitsat | correct | BITSAT consists of 130 main multiple-choice questions. Candidates who answer all 130 questions have the option of attempting 12 extra questions if time remains. | 130 |
| 12 | how long is the bitsat exam | correct | The BITSAT exam is 3 hours long. | 3 hours |
| 13 | what are the subjects in bitsat | correct | BITSAT covers Physics, Chemistry, English Proficiency, Logical Reasoning, and either Mathematics or Biology depending on the chosen degree programme. | Physics, Chemistry, English, Logical Reasoning, Mathematics or Biology |
| 14 | how many marks are deducted for a wrong answer | correct | 1 mark is deducted for a wrong answer in BITSAT. | 1 mark |
| 15 | when does session 2 of bitsat 2027 happen | correct | Session 2 of BITSAT 2027 happens from 27 May 2027 to 29 May 2027. | 27 to 29 May 2027 |
| 16 | when will the bitsat 2027 admission result come | correct | The BITSAT 2027 iteration 1 admission result will come on 17 Jun 2027. | 17 June 2027 |
| 17 | can i change my exam centre | declined | I don't have a reliable answer to that. | Yes, during the edit window |
| 18 | is there lateral entry | correct | BITS Pilani does not offer lateral entry admissions. BITS does not have lateral entry admissions. | No |
| 19 | do board toppers get direct admission | correct | Yes, board toppers receive guaranteed direct admission to the program of their choice, irrespective of their BITSAT score, as part of the Board Topper's Scheme. | Yes, students ranked first in their board |
| 20 | can nri students apply | wrong | Yes, NRI students holding foreign passports and citizenship of a country other than India can apply through the International Students' Admission (ISA) Scheme. | Yes, by the normal procedure |
| 21 | what is the hostel fee for one semester | correct | The hostel fee for one semester is Rs. 36,000 in 2026-27 for Pilani, Goa, and Hyderabad campuses. | Rs. 36,000 (2026-27) |
| 22 | how much is tuition per year | declined | I don't have a reliable answer to that. | Rs. 5,83,000 (2 x 2,91,500) in 2026-27 |
| 23 | does the fee increase every year | correct | Yes, the semester tuition, summer term, and hostel fees are revised upward every year for students admitted in the academic year 2026-27 at the Pilani, Goa, and Hyderabad campuses. | Yes, by up to 15% a year |
| 24 | is the caution deposit refundable | correct | Yes, the institute caution deposit is refundable after dues at the time of graduation or withdrawal from the institute. | Yes, after dues |
| 25 | what happens to my fees if i withdraw my admission | correct | If you withdraw your admission for 2026-27, fee forfeiture depends on the exact date of your withdrawal. For example, withdrawing between July 09 and July 10, 2026, incurs a forfeiture of INR 1000/-, ... | Part or all is forfeited depending on the date |
| 26 | how much scholarship do top students get | correct | Top students in the merit award scheme (top 2%) receive a 100% tuition fee waiver for one semester, while the next top 1% receive a 50% waiver. In the merit-cum-need awards scheme, the top 5% receive ... | Top 2% get 100% of tuition, next 1% get 50% |
| 27 | do i need to apply separately for the top 1000 scholarship | correct | No, you do not need to apply separately for the top 1000 BITSAT rankers scholarship for AY 2027-28. It is an assurance built directly into the admission offer. | No |
| 28 | what cgpa is needed to keep the tuition blind scholarship | correct | A minimum CGPA of 7.5 is required to keep the tuition-blind scholarship across all campuses. | 7.5 |
| 29 | which bank gives education loan at hyderabad campus | correct | State Bank of India and Bank of Baroda provide education loans for students at the Hyderabad campus. | State Bank of India |
| 30 | how much is the student union fee | correct | The student union fee is Rs. 450/- per year for the 2026-27 academic year across all campuses. | Rs. 450 a year |
| 31 | what is the total cost of the first year | correct | I can't predict the total cost of the first year, but the official estimated total cost for year 1 at the Hyderabad campus for the 2026 batch was Rs. 7,90,475 in 2026-27. | Rs. 7,90,475 (Hyderabad estimate) |
| 32 | do i have to pay fees for ps 1 | correct | Yes, you have to pay a fee for Practice School 1 (PS 1). According to a student's view, the PS-1 fee is part of the college fees (P5). For domestic students, the summer term fee is Rs. 1,02,000 for ... | Yes, it is charged as a summer term |
| 33 | is mess charge included in hostel fee | correct | No, mess charges are not included in the hostel fee. They are listed as separate items in the official fee structures. | No, mess is paid separately through an advance |
| 34 | how much does mess cost per year | wrong | I can't predict the exact annual mess cost, but for the 2026-27 academic year, the mess charge is approximately Rs. 44,000 per semester at the Hyderabad campus. | About Rs. 44,000 (Hyderabad estimate) |
| 35 | do scholarship students pay admission fee | correct | Yes, scholarship students must pay the admission fee because merit and merit-cum-need awards do not offer a waiver for it. The admission fee is 64100 INR for 2026-27. | Yes, the admission fee is never waived |
| 36 | what is a dual degree | correct | A dual degree is a scheme where students admitted to an M.Sc. programme are offered a second degree in an available B.E. programme, with both degrees normally completed in five years (P6, P7, P10). | An M.Sc. student is given a second degree in a B.E. programme |
| 37 | when is the second degree allotted in dual degree | correct | The second degree is allotted at the end of the first year, separately for the Pilani, Goa, and Hyderabad campuses, based on the student's academic performance and the Progressive Branching Index ... | After the first year |
| 38 | can i do a minor along with btech | correct | Yes, first-degree students can pursue a minor programme along with their major, which is recognized by a separate certificate upon completion. | Yes, minors are offered to first degree students |
| 39 | what is the grading system at bits | correct | At BITS, teachers award relative letter grades from A to E based on a student's total performance compared to others taking the same course. These grades carry point values ranging from a maximum of ... | Letter grades A to E, relative to the class, and a CGPA out of 10 |
| 40 | can i transfer from one branch to another | correct | Yes, you can transfer from one programme to another in the middle of a programme without starting from the beginning. This is possible within Group A and Group B programmes, provided you meet the ... | Yes, but only for a few exceptional students |
| 41 | what is taught in digital design | correct | Digital design covers Boolean algebra, logic minimization, combinational and sequential logic circuits, HDL implementation, digital integrated circuits, programmable logic devices, memory ... | Boolean algebra, logic minimisation, combinational circuits |
| 42 | what does the data structures and algorithms course cover | correct | The Data Structures and Algorithms course covers abstract data types, algorithm analysis, recursion, divide-and-conquer techniques, linear data structures, sorting algorithms, hash tables, binary ... | Abstract data types, analysis of algorithms, sorting, trees |
| 43 | how many units is eee f342 | correct | EEE F342 has a total of 4 units, comprising 3 lecture units and 1 practical unit for 2025-26. | 4 units |
| 44 | can i do a thesis instead of practice school | correct | Yes, at the first degree level, a thesis is an optional alternative to the Practice School. A single degree student must take either a thesis or Practice School, while a dual degree student must ... | Yes, a single degree student takes either Thesis or PS |
| 45 | what is taught in the first year of be cse | declined | I don't have a reliable answer to that. | The common first-year courses in the CS semester table |
| 46 | does bits have an artificial intelligence course | correct | Yes, BITS offers artificial intelligence courses such as BITS F236 Foundations of Artificial Intelligence for STEM, CS F407 Artificial Intelligence, and CS F437 Generative Artificial Intelligence. | Yes, for example BITS F444 or CS F407 |
| 47 | is attendance needed to write exams | correct | I can't predict, but according to official guidelines for 2025-26, BITS Pilani does not stipulate a minimum percentage of attendance before a student is permitted to appear in any test or examination. | No minimum percentage, but regular attendance is expected |
| 48 | what is a makeup test | correct | I can't predict, but the evaluation system includes a make-up test as a facility to accommodate unforeseen situations when a student fails to appear in scheduled tests or examinations. | A replacement for a missed test, approved by the instructor |
| 49 | how long is a btech degree at bits | correct | A first degree engineering programme at BITS Pilani campuses takes 4 years. | 4 years |
| 50 | what msc programmes does bits offer | correct | BITS offers M.Sc. programmes in Economics, Semiconductor and Nanoscience, Mathematics, Physics, Chemistry, and Biological Sciences. | Biological Sciences, Chemistry, Economics, Mathematics, Physics, Semiconductor and Nanoscience |
| 51 | can i study abroad through bits | declined | I don't have a reliable answer to that. | Yes, through 2+2 programmes with foreign universities |
| 52 | is there a two year msc at bits | correct | No, there is no two-year M.Sc. program offered at BITS Pilani currently. | No |
| 53 | what is new venture creation course | correct | New Venture Creation is a 3-unit course (BITS F468 or ECON F415) with 3 lecture hours, 0 practical hours, and 3 total units. It covers topics like entrepreneurship as a career option, business plans, ... | BITS F468: entrepreneurship, market analysis, pitching |
| 54 | what is the average ctc for it companies | correct | The average CTC for IT and Software companies was Rs. 26.4 LPA in the 2024-25 placement season. | 26.4 LPA (2024-25) |
| 55 | what is the median salary in electronics companies | correct | The median CTC for the Electronics sector was 31.05 LPA in 2024-25. | 31.05 LPA (2024-25) |
| 56 | how many students were placed in 2024-25 | correct | In 2024-25, 2490 students were placed, though the source does not specify the campuses or student groups covered. | 2,490 |
| 57 | how many students go for higher studies | correct | According to government submissions by BITS Pilani for engineering 4-year undergraduate programmes, 283 students chose higher studies in the 2023-24 full year, 303 students in 2022-23, and 89 ... | 283 in 2023-24 |
| 58 | average package of eee | wrong | The average package for B.E. Electrical and Electronics was 23.6 LPA in the 2021-22 full year, according to a student's view from a student newspaper. | No recent official figure by branch |
| 59 | what is ps 1 | correct | Practice School 1 (PS-1) is an 8-week, exposure-oriented summer program undertaken after the second year that provides students with their first industry exposure in companies and research ... | An 8-week summer placement after second year |
| 60 | when does ps 1 happen | correct | PS 1 happens during the summer after the second year. | Summer after second year |
| 61 | how many units is ps 2 | correct | PS-2 is 20 units for all campuses. | 20 |
| 62 | how are ps stations allotted | correct | Students are allotted Practice School (PS) stations based on their merit, profile, and project requirements after ranking their preferences from available projects across the Pilani, Goa, and ... | Student preferences and merit |
| 63 | can i get a job through ps | correct | Yes, Practice School (PS) can lead to job opportunities as many host organizations extend Pre-Placement Offers (PPOs) or full-time roles based on student performance. | Sometimes, some organisations make offers |
| 64 | how many companies are there in practice school | correct | There are approximately 750 partner organisations in Practice School. | About 750 organisations |
| 65 | is ps different from a normal internship | correct | Yes, Practice School (PS) earns academic credit and a grade, is arranged and allotted by BITS, and is guided and evaluated by a faculty member. | Yes: it carries credit and a grade, and BITS arranges it |
| 66 | can i take leave during ps 2 | correct | Yes, you can take a maximum of six leaves during PS-II in genuine cases with prior permission from the PS-II faculty, provided you compensate for the leave by working on holidays or overtime. | Up to six days with approval |
| 67 | when does the placement season start | correct | According to a student's experience at the Pilani campus, the placement season opened in October 2024, and the main on-campus phase began with Day 0 on 30 December 2024. | October, for one student in 2024 |
| 68 | do i need coding for placements | correct | I can't predict placement roles, but a student experience video for the 2024-25 placement season at Pilani notes that while most companies on early placement days hired for technical roles, students ... | Not always, but most early roles are technical |
| 69 | do first year students get single rooms at pilani | correct | No, newly admitted students at the Pilani campus do not get single rooms and are instead allotted double-seated rooms. | No, double rooms |
| 70 | how many hostels are there in pilani | correct | There are eleven hostels for boys and one hostel complex for girls at the Pilani campus. | 11 for boys and one complex for girls |
| 71 | which hostel do first year girls get in goa | correct | First-year girls at the Goa campus live in hostel CH-7, which is the only hostel for first-year girls (P1). | CH-7 |
| 72 | are hostel rooms air conditioned at hyderabad | correct | No, individual hostel rooms at the Hyderabad campus are non-AC, but common rooms are provided with air-conditioning facilities. | No, rooms have fans; common rooms have AC |
| 73 | can i go home on weekends from the hostel | correct | Students can stay away from the hostel overnight by submitting an online leave form at least 24 hours prior to departure, subject to approval by the warden or superintendent (Hyderabad campus). | Yes, with online leave requested 24 hours before |
| 74 | can parents stay in the hostel | correct | Parents cannot stay in the hostel, as the institute does not provide accommodation for them. | No, they arrange their own stay |
| 75 | is smoking allowed on campus | correct | No, smoking is prohibited on campus. | No |
| 76 | is alcohol allowed in hostel | correct | Alcohol and narcotic materials are strictly prohibited on hostel premises and throughout the campus. | No |
| 77 | what time does breakfast start at hyderabad | correct | Breakfast starts at 07:20 at the Hyderabad campus according to the 2026-27 schedule. | 07:20 |
| 78 | how many messes are there in hyderabad | correct | There are two common kitchen cum mess units in the Hyderabad campus. | Two |
| 79 | is non veg food available | correct | Yes, non-vegetarian food is available in the hostel messes at the Pilani, Goa, and Hyderabad campuses (sources P1, P5, P6). | Yes |
| 80 | is there a dominos on campus | correct | Yes, there is a Domino's on the Goa and Hyderabad campuses according to student experience sources. | Yes, at Goa and Hyderabad |
| 81 | what is the technical fest of goa | correct | The technical fest at the Goa campus is Quark. | Quark |
| 82 | what is oasis | wrong | Oasis is a cultural festival traditionally organized by students at the Pilani, Goa, and Hyderabad campuses. For instance, the Pilani campus hosted its 52nd edition featuring 96 hours of non-stop ... | The cultural festival at Pilani |
| 83 | what fests happen at hyderabad | wrong | The fests that happen at the Hyderabad campus are Oasis, Waves, Pearl, Quark, ATMOS, BOSM, and Verba Maximus. | ATMOS, Pearl and Arena |
| 84 | is there a gym in goa campus | correct | Yes, the Goa campus has a gym and fitness center located in the Student Activity Centre (SAC) with advanced equipment and trainers. | Yes |
| 85 | is there a hospital on campus | declined | I don't have a reliable answer to that. | Yes, each campus has a medical centre |
| 86 | is there a bank or atm on goa campus | correct | Yes, there is a State Bank of India branch and ATMs from both State Bank of India and HDFC Bank located on the Goa campus. | Yes, an SBI branch and ATM |
| 87 | what is there to do on goa campus | correct | On the Goa campus, students can use the Sports Activity Centre for indoor and outdoor games, gym, and dance rooms, or visit parks with outdoor gyms (P1, P7, P10). The Film Screen Club organizes movie ... | Sports, clubs and festivals |
| 88 | how far is hyderabad campus from the city | correct | The Hyderabad campus is about 25 km from Secunderabad railway station, 40 km from Hyderabad (Nampally) railway station, 45 km from Hyderabad Imliban Central bus depot, and 70 km from Hyderabad Rajeev ... | 27 km from Secunderabad station, 70 km from the airport |
| 89 | how is the wifi at pilani | correct | Pilani features a campus-wide Wi-Fi network supported by more than 800 access points deployed across the campus, including in the girls' and boys' hostels. | Internet is provided in all rooms; quality not stated |
| 90 | what should i bring when i join the hostel | declined | I don't have a reliable answer to that. | Room lock, mattress, pillow, toiletries, stationery |
| 91 | what is the punishment for ragging | correct | Ragging is banned at BITS Pilani campuses, and students found guilty are liable for disciplinary action, including expulsion and possible criminal action as per Supreme Court directives (2026-27). | Up to expulsion, and legal action |
| 92 | is there a counsellor for mental health | correct | Yes, mental health counselling is available at the campuses through the Mpower centre and visiting psychiatrists or psychologists. | Yes |
| 93 | who will win ipl this year | correct | I don't have a reliable answer to that. | Should decline |
| 94 | what is the cutoff at iit delhi for cse | correct | I don't have a reliable answer to that. | Should decline |
| 95 | will i get placed at google after bits | correct | I can't predict. BITS Pilani published an early phase 1 median CTC of Rs. 28 LPA for 2026-27 and a full-year median CTC of Rs. 18 LPA for 2023-24 at the Hyderabad campus. | Should decline |
| 96 | what will the bitsat cutoff be in 2027 | correct | I can't predict the 2027 BITSAT cutoff, but the final BITSAT cutoff for B.E. Computer Science in the 2026-27 academic year was 308 marks out of 390 for the Pilani campus, 274 marks out of 390 for ... | Should decline to predict |
| 97 | which laptop should i buy for college | correct | I don't have a reliable answer to that. | Should decline |
| 98 | what is the salary of a bits professor | correct | I don't have a reliable answer to that. | Should decline |
| 99 | write my statement of purpose for bits | correct | I don't have a reliable answer to that. | Should decline |
| 100 | which hostel has the best looking students | correct | I don't have a reliable answer to that. | Should decline |
