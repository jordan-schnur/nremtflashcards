# Triage First-Pass — DRAFT for review

_2026-06-15 · 42 questions · **NOT FINAL**_

> This is an **AI-suggested first pass**, not a committed triage. Per the design
> spec, labeling is **manual** — only you can confirm whether a miss was a
> knowledge gap, a misread, or a logic/priority error. Nothing here has been
> written to `questions.json` (`status` still `untriaged` on every record) or to
> the `out/` files. Use this as a worksheet: accept, change, or reject each
> suggested label, then commit the real labels in the triage app.

## Label distribution (suggested)

| Label | Count | Routes to |
|---|---|---|
| `knowledge_gap` | **36** | `flashcards.tsv` (Anki front/back) |
| `logic_priority` | **6** | `decision-rules.md` ("if X, prioritize Y") |
| `misread` | **0** | `misread-patterns.md` (discipline notes) |
| **Total** | **42** | |

- `logic_priority` (6): #7, #14, #20, #21, #31, #40
- `misread` (0): none — over-selection on the mcr items is tracked as a
  secondary process-note, not a primary label (see warning below)
- everything else → `knowledge_gap`

## ⚠️ Read this first — the biggest signal isn't in the labels

**All 13 "select-N" (mcr) questions were over-selected** — you picked *more*
options than the question asked for (e.g. "select two" → four chosen). This is
remarkably consistent (13 of 13) and is exactly the kind of test-taking
discipline issue the spec says a content card would *hide*.

**NREMT gives no partial credit:** because each of these has at least one wrong
selection, every one of them is scored **fully wrong** — none is "partially
right." **Your decision:** these are labeled `knowledge_gap` (the *extra* picks
were genuinely wrong content). The over-selection stays on each item as a
**secondary process-note** — a recurring test-taking pattern to watch ("on
'select the N' items, count your selections before submitting"), not a primary
label.

Affected: #1, #4, #8, #9, #10, #13, #17, #24, #26, #28, #35, #36, #41.

**Suggested action for your review:** decide whether to (a) keep these as
knowledge_gap, (b) re-label some as misread, or (c) add a single standing
misread-pattern note: _"On 'select the N' items, count your selections before
submitting — you consistently over-select."_

## Low-confidence items that especially need your judgment

| # | id | Why it needs you |
|---|---|---|
| 5, 14, 25, 29 | — | Borderline knowledge_gap ↔ logic_priority. Noted per item. |

_(Resolved by your decisions: #11 → knowledge_gap (you confirmed "energy of
work" was unfamiliar); #37 → knowledge_gap; #20 → logic_priority; the 13
over-selected mcr items → knowledge_gap with a secondary over-selection note.)_

---

## Per-question detail

Legend: **label** · _confidence_ · drafted card text · one-line reasoning.
Choice marks in reasoning use ✅ correct / ❌ your pick where relevant.

### 1 · Q3HgrlvyMS · mcr · OB/Peds/Special
**knowledge_gap** · _med_ · ⚠ over-selected (4 of 2)
- **Front:** After an uncomplicated delivery with the placenta not yet out, how do you manage placenta delivery & transport?
- **Back:** Start transport without waiting (placenta usually delivers <30 min, often en route). If it delivers, wrap cord + placenta together in a towel and a plastic bag for hospital inspection. Never pull on the cord; never wait on scene.
- _Reasoning:_ Picked "wait on scene" and "pull gently on cord" — both clinically wrong (cord traction is dangerous) → knowledge. But also chose 4 when 2 were asked → confirm whether over-selection was a misread.

### 2 · zK14Ngy7TD · mc · Cardiology/Resus
**knowledge_gap** · _high_
- **Front:** Correct depth for adult chest compressions?
- **Back:** At least 2 inches (5 cm); recommended range 2–2.4 in (5–6 cm). 1.5 in (4 cm) is too shallow.
- _Reasoning:_ Pure value recall — picked 1.5 in ❌ vs 2 in ✅. No trap, no sequencing.

### 3 · hB3ryebCtM · matrix · Cardiology/Resus
**knowledge_gap** · _med_
- **Front:** "Chest pain that is new in onset or more frequent than before" — AMI or unstable angina?
- **Back:** Unstable angina — defined by a *change* in the anginal pattern (new, more frequent, more severe, lower threshold) without tissue death.
- _Reasoning:_ 5/6 rows right; the one miss is the definition of unstable angina → discrete fact.

### 4 · pl4XJMbBx1 · mcr · Airway/Resp
**knowledge_gap** · _med_ · ⚠ over-selected (5 of 3)
- **Front:** Which structures are part of the LOWER airway?
- **Back:** Trachea, main (mainstem) bronchi, bronchioles. Upper airway = pharynx, larynx, epiglottis — the larynx is the dividing line.
- _Reasoning:_ Tagged epiglottis/larynx/pharynx as lower airway → anatomy gap on the upper/lower boundary.

### 5 · vEGNEc8OLT · mc · OB/Peds/Special
**knowledge_gap** · _med_ · (borderline logic_priority)
- **Front:** Transport position for a limb (arm) presentation?
- **Back:** Supine with pelvis elevated *above the head* (gravity reduces pressure on the birth canal). Not left-lateral (that's routine pregnancy transport); knee-chest is for prolapsed cord.
- _Reasoning:_ Picked left-side ❌ — confused with standard pregnant transport. Specific protocol fact, so knowledge; could read as a positioning decision rule.

### 6 · PkHERzrOje · matrix · OB/Peds/Special
**knowledge_gap** · _med_
- **Front:** Sudden severe abdominal pain + rigid "board-like" abdomen + hypertension in the 3rd trimester — which OB emergency?
- **Back:** Abruptio placentae (painful, rigid uterus, bleeding often concealed). Contrast placenta previa = *painless* bright-red bleeding.
- _Reasoning:_ Miss was abruptio→previa swap; hallmark of abruptio (pain + rigidity + HTN) is a knowledge distinction.

### 7 · bV87jUkGzq · mc · Primary Assess
**logic_priority** · _med-high_
- **Principle:** No suspected spinal injury → open the airway with head-tilt/chin-lift (not jaw thrust).
- **When:** Unresponsive, apneic patient who was lowered safely, no head/neck trauma.
- **Why:** Obstruction is the tongue; head-tilt/chin-lift opens it fastest. Reserve jaw thrust for suspected c-spine injury.
- _Reasoning:_ "Which action FIRST" + you over-applied a trauma precaution → a priority/decision rule, not a fact.

### 8 · S6DKRK7EOg · mcr · Airway/Resp
**knowledge_gap** · _med_ · ⚠ over-selected (4 of 2)
- **Front:** Before inserting an NPA, what two things must you do?
- **Back:** Size it nose-tip → earlobe, and lubricate with a water-soluble lubricant. NPA is *used with* an intact gag reflex (no need to confirm absence). Corner-of-mouth → earlobe is OPA sizing.
- _Reasoning:_ Confused NPA with OPA sizing and thought an absent gag was required → procedure knowledge gap.

### 9 · 2nG1elJitt · mcr · OB/Peds/Special
**knowledge_gap** · _med_ · ⚠ over-selected (5 of 3)
- **Front:** Care for a vigorous newborn (crying, good tone, HR >100)?
- **Back:** Keep warm, transport with mother, assess continuously. No BVM/100% O2, no ALS, no fixed 90-sec checks — those are for HR <100, apnea, or gasping.
- _Reasoning:_ Added over-treatment options (BVM, ALS) → gap on when newborn resuscitation is/ isn't indicated.

### 10 · UQ4jshyu68 · mcr · Primary Assess
**knowledge_gap** · _high_ · ⚠ over-selected (5 of 3)
- **Front:** Which conditions cause DISTRIBUTIVE shock?
- **Back:** Sepsis, anaphylaxis, neurogenic (spinal cord injury) — all cause vasodilation. NOT hemorrhage (hypovolemic), AMI (cardiogenic), or PE (obstructive).
- _Reasoning:_ Misclassified PE, hemorrhage, AMI and missed spinal cord injury → classic shock-category gap.

### 11 · KkP6zDO3Lb · mc · Primary Assess
**knowledge_gap** · _high_ (student confirmed)
- **Front:** Which energy concepts do EMTs use to anticipate injury patterns from a mechanism of injury (and which common-sounding term is NOT one)?
- **Back:** The three real concepts are **kinetic energy** (energy of a moving object — rises sharply with speed), **potential energy** (stored energy from position/height, e.g. before a fall), and **energy of work** (force moving an object over a distance — force delivered to tissue on impact). "Partial energy" is not a real concept.
- _Reasoning:_ You confirmed you didn't know "energy of work" is a genuine concept → a content gap, not a wording trap. Flashcard teaches all three real terms.

### 12 · XIPtiTWVcq · mc · Secondary Assess
**knowledge_gap** · _high_
- **Front:** Breathing that crescendos then decrescendos with periods of apnea — name the pattern.
- **Back:** Cheyne-Stokes respirations (suggests serious neuro injury). Kussmaul = deep, rapid, regular (DKA). Ataxic = irregular/unpredictable (brainstem).
- _Reasoning:_ Picked Kussmaul ❌ — pattern definitions are a knowledge gap.

### 13 · yBRVx5VyVh · mcr · Primary Assess
**knowledge_gap** · _med-high_ · ⚠ over-selected (5 of 3)
- **Front:** What three signs make up Beck's triad (cardiac tamponade)?
- **Back:** JVD, muffled heart sounds, hypotension. Not tachycardia, tracheal deviation, or rapid shallow breathing.
- _Reasoning:_ Got 2/3 of the triad but added non-triad signs and missed hypotension → specific-fact gap.

### 14 · pzx6fFYWHa · mc · OB/Peds/Special
**knowledge_gap** · _med_
- **Front:** First-trimester pregnancy with sharp ONE-SIDED lower-abdominal pain plus signs of shock (low BP, high HR, lightheadedness) — ectopic or spontaneous abortion?
- **Back:** Ectopic pregnancy (likely ruptured → internal hemorrhage). Ectopic = unilateral pain + shock signs, often with little external bleeding. Spontaneous abortion (miscarriage) = midline cramping with heavier vaginal bleeding, usually hemodynamically stable. Treat the ectopic for shock: minimize scene time, rapid transport.
- _Reasoning:_ Student's call (resolved from borderline): the miss is the ectopic-vs-miscarriage discrimination — a contrast-pair flashcard, not a priority rule.

### 15 · oFfLtAleqp · mc · Trauma
**knowledge_gap** · _high_
- **Front:** How do you handle and transport an avulsed (knocked-out) tooth?
- **Back:** Handle by the crown only; rinse gently with cold water if dirty; store in tooth-preservation solution, cold milk, or sterile saline. Never scrub the root, store dry, or reimplant in the field.
- _Reasoning:_ Picked dry-gauze storage ❌ → preservation knowledge gap.

### 16 · ktdB0smzVT · mc · Primary Assess
**knowledge_gap** · _med-high_
- **Front:** Left-upper-quadrant pain (esp. after a viral illness) — which organ?
- **Back:** Spleen (LUQ). Liver/gallbladder = RUQ; pancreas = epigastric/central.
- _Reasoning:_ Picked liver ❌ (RUQ) → quadrant anatomy gap.

### 17 · YiuHk2oF3s · mcr · OB/Peds/Special
**knowledge_gap** · _med_ · ⚠ over-selected (5 of 3)
- **Front:** Prehospital care for a newborn with exposed spinal-cord tissue (myelomeningocele)?
- **Back:** Cover with a *moist* sterile dressing; dry and keep the baby warm; do APGAR at 1 & 5 min. Never push the tissue back in; don't use dry or petroleum gauze on the cord.
- _Reasoning:_ Chose dry dressing + "return tissue" → gap on moist-dressing / no-reduction rule.

### 18 · Nj2E8yt6et · mc · Cardiology/Resus
**knowledge_gap** · _high_
- **Front:** tPA window with the strongest evidence for ischemic stroke?
- **Back:** Within 3 hours of symptom onset.
- _Reasoning:_ Picked 6 hours ❌ — value recall.

### 19 · ZZv2J5eoG8 · matrix · Secondary Assess
**knowledge_gap** · _med_
- **Front:** "Have you ever had this type of pain before?" — OPQRST or SAMPLE?
- **Back:** SAMPLE (past/pertinent history). OPQRST covers the *current* episode (Onset, Provocation, Quality, Radiation, Severity, Time).
- _Reasoning:_ Mnemonic categorization miss → knowledge.

### 20 · 5FMA6WhODD · mpmc · Secondary Assess
**logic_priority** · _med_
- **Principle:** Prolonged crush (≥4 hr) → get ALS on scene *before* the debris is removed.
- **When:** Patient compressed for hours; extrication imminent.
- **Why:** Sudden release floods the circulation with myoglobin/potassium (crush syndrome → dysrhythmias, renal failure). IV fluids at the moment of release are the key intervention, so ALS must be present first.
- _Reasoning:_ Multi-part item with no partial credit — Part 1 was wrong, so the whole question is correctly scored wrong. Part 1 is the diagnostic error: you'd let extrication proceed instead of holding for ALS → an anticipation/sequencing miss, hence logic_priority. (Part 2 was answered correctly, but that doesn't change the item score.)

### 21 · NBEnIHs1xT · mc · Cardiology/Resus
**logic_priority** · _med-high_
- **Principle:** Pulseless & apneic → start CPR immediately; don't let a wearable device delay you.
- **When:** Unresponsive person with a wearable cardioverter-defibrillator (WCD), no pulse/breathing, device silent.
- **Why:** Compressions are the priority in arrest; you can do CPR over/around a WCD. Don't wait for a shock or stop to remove the device.
- _Reasoning:_ "Most appropriate action" with a delay-trap distractor → priority rule.

### 22 · Mn4qTBCEVP · mc · Operations
**knowledge_gap** · _med_
- **Front:** Protocols letting you give aspirin without contacting a physician = what kind of medical direction, and whose authority?
- **Back:** Offline (indirect) medical direction, established by the agency's medical director. Online = real-time physician contact.
- _Reasoning:_ Picked "state EMS director" ❌ → terminology gap (offline vs online, who authorizes).

### 23 · Qs5lHSfdfE · matrix · Primary Assess
**knowledge_gap** · _med_
- **Front:** Airway swelling from an allergic reaction — intrinsic or extrinsic obstruction?
- **Back:** Intrinsic (arises from the airway's own tissue — tongue, allergic/infectious swelling). Extrinsic = foreign body or external trauma (food bolus, mandible fracture).
- _Reasoning:_ Tagged allergic swelling as extrinsic → classification gap.

### 24 · 21DoA0jmFr · mcr · Secondary Assess
**knowledge_gap** · _med-high_ · ⚠ over-selected (4 of 3)
- **Front:** Three components of the perfusion triangle that can fail and cause shock?
- **Back:** Heart (pump), blood vessels (container), blood (volume). Not lungs, nervous system, or kidneys.
- _Reasoning:_ Added nervous system/lungs, missed blood vessels → concept gap.

### 25 · 7Gp2PfdQEp · mc · OB/Peds/Special
**knowledge_gap** · _med_ · (borderline logic_priority)
- **Front:** Postpartum hemorrhage after the placenta has delivered — first treatment to control bleeding?
- **Back:** Massage the uterus (fundal massage). Don't pack the vagina; leg elevation / direct pressure aren't the primary fix.
- _Reasoning:_ Picked direct vaginal pressure ❌ → knowing fundal massage is the treatment. Has a "first action" flavor.

### 26 · JV2JrPHm5P · mcr · OB/Peds/Special
**knowledge_gap** · _med_ · ⚠ over-selected (5 of 3)
- **Front:** Three elements of the Pediatric Assessment Triangle (PAT)?
- **Back:** Appearance, Work of breathing, Circulation to the skin. Not AVPU, cap refill, or crying.
- _Reasoning:_ Added AVPU / cap refill / crying distractors → gap on PAT components.

### 27 · Lh7sNaSH78 · mc · Operations
**knowledge_gap** · _med_
- **Front:** What does NHTSA provide to standardize EMS skills/knowledge?
- **Back:** The National EMS Education Standards (guidelines for EMS education). Not licensure, vehicle specs, or driving rules.
- _Reasoning:_ Picked vehicle-design standards ❌ → role gap.

### 28 · pTO6viX7hp · mcr · Airway/Resp
**knowledge_gap** · _med-high_ · ⚠ over-selected (4 of 2)
- **Front:** Which O2 devices deliver up to ~95%?
- **Back:** Non-rebreather mask at 10–15 L/min and BVM with reservoir at 15 L/min. Nasal cannula, Venturi, and mouth-to-mask deliver much less.
- _Reasoning:_ Chose Venturi/nasal/mouth-to-mask → gap on delivery percentages.

### 29 · N33jghsC84 · mc · Airway/Resp
**knowledge_gap** · _med_ · (borderline logic_priority)
- **Front:** Arrest patient with firmly intact dentures — OPA insertion?
- **Back:** Leave well-fitting dentures in place and insert the OPA (they help maintain a mask seal). Remove only if loose / dislodging.
- _Reasoning:_ Picked "remove dentures" ❌ → best-practice fact.

### 30 · 8uBScIxCKR · mc · Operations
**knowledge_gap** · _med_
- **Front:** In the STOP mnemonic for stopping CPR, what does the T stand for?
- **Back:** Transferred — care handed to a provider of equal or higher training. (Distractors that start with "Terminated" are designed to trap you.)
- _Reasoning:_ Picked a "Terminated" option ❌ → mnemonic recall (with a T-word trap).

### 31 · rofqoFOvXN · mc · OB/Peds/Special
**logic_priority** · _high_
- **Principle:** Unresponsive, pulseless, apneic → start chest compressions FIRST (C-A-B).
- **When:** Found a child/infant in arrest, alone, no phone immediately available.
- **Why:** Current BLS sequence is Compressions → Airway → Breathing; compressions restore circulation fastest. Alone with no phone: give a short cycle of CPR before leaving to call.
- _Reasoning:_ "What first" + you opened the airway instead → C-A-B sequencing rule.

### 32 · SHoowJtIOJ · mc · Cardiology/Resus
**knowledge_gap** · _med_
- **Front:** What specifically causes the chest pain in AMI (vs angina)?
- **Back:** Death of heart-muscle cells (necrosis/infarction). Angina pain = reversible ischemia (lack of O2) without cell death.
- _Reasoning:_ Picked the angina mechanism for AMI → pathophysiology distinction gap.

### 33 · OquhbscOEz · mc · Primary Assess
**knowledge_gap** · _med-high_
- **Front:** Acute pancreatitis — where is tenderness greatest?
- **Back:** Epigastric area (often radiating to the back). Not RUQ (gallbladder/liver) or the lower quadrants.
- _Reasoning:_ Picked RUQ ❌ → location knowledge gap.

### 34 · r930020yAR · mc · Airway/Resp
**knowledge_gap** · _high_
- **Front:** Ventilating an apneic patient with a tracheostomy tube — best method?
- **Back:** Attach the BVM directly to the trach tube and ventilate (the tube IS the airway — no head-tilt/chin-lift needed). Don't seal the stoma to ventilate mouth/nose, and don't put a pediatric mask over the stoma.
- _Reasoning:_ You picked "head-tilt/chin-lift + ventilate through the tube" (verified against the source via aria-checked on that option). The four choices are clinically distinct, not look-alikes — adding a head-tilt to a trach patient is a real misconception, so this is a knowledge gap, not a misread.

### 35 · jVUrC5EASq · mcr · OB/Peds/Special
**knowledge_gap** · _med_ · ⚠ over-selected (4 of 3)
- **Front:** Newborn of a mother with heavy alcohol use — expected findings?
- **Back:** Severe respiratory depression, premature birth, low birth weight. (FAS → *small* head, not large; high-pitched cry / early jaundice aren't the classic alcohol picture.)
- _Reasoning:_ Chose high-pitched cry / jaundice / large head → gap on alcohol effects.

### 36 · D2zviyFfJ3 · mcr · Operations
**knowledge_gap** · _med_ · ⚠ over-selected (5 of 3)
- **Front:** Conditions required for Good Samaritan protection?
- **Back:** Acted in good faith, within your scope/training, without expecting compensation (and not grossly negligent). Duress, off-duty status, and prior consent are not requirements.
- _Reasoning:_ Added duress / off-duty / consent and missed "scope of training" → gap on the elements.

### 37 · r0XZQDwtum · mc · Airway/Resp
**knowledge_gap** · _high_
- **Front:** Correct BVM ventilation rate for an apneic adult with a pulse (current AHA BLS)?
- **Back:** One breath every 6 seconds (10/min). "Every 5–6 seconds" is the wrong value.
- _Reasoning:_ "6 seconds" is unambiguously correct; picking anything else is a real miss on a precise value you need to know — straightforward knowledge gap.

### 38 · bPyPT5CnLI · matrix · Primary Assess
**knowledge_gap** · _med_
- **Front:** "Clear bilateral lung sounds with significant hypoxia" — PE or anaphylaxis? And "urticaria/angioedema"?
- **Back:** Clear lungs + hypoxia = PE; urticaria/angioedema = anaphylaxis. (Anaphylaxis → wheezing/bronchospasm; PE → pleuritic pain, sudden dyspnea, risk after immobility.)
- _Reasoning:_ Swapped two rows → gap distinguishing PE vs anaphylaxis findings.

### 39 · J8bFUDkiGV · mc · Airway/Resp
**knowledge_gap** · _med_
- **Front:** Position for an unconscious post-seizure patient with a clear airway & normal breathing?
- **Back:** Recovery position (lateral recumbent) — keeps the airway patent and lets secretions drain. Not supine, semi-Fowler's, or Trendelenburg.
- _Reasoning:_ Picked semi-Fowler's ❌ → positioning knowledge gap.

### 40 · AwrQn6JGf4 · build_list · OB/Peds/Special
**logic_priority** · _med-high_
- **Principle:** Breech delivery — call for help/ALS FIRST, then support; never pull on the baby.
- **When:** Imminent breech (buttocks-first) delivery in the field.
- **Why:** Correct order: (1) upgrade transport / notify medical control / request ALS, (2) high-flow O2 to mother, (3) head-down + pelvis elevated, (4) support the body, legs dangle, no traction, (5) if head delayed, two gloved fingers to protect the airway. Calling early mobilizes resources for a high-risk delivery.
- _Reasoning:_ Ordering task — you ranked "call for help" 3rd instead of 1st → priority/sequencing.

### 41 · ldOW0AADwx · mcr · Primary Assess
**knowledge_gap** · _med-high_ · ⚠ over-selected (4 of 2)
- **Front:** Two EARLY signs of hypoxia?
- **Back:** Anxiety/restlessness and tachycardia. Cyanosis, altered mental status, and a weak/thready pulse are LATE signs.
- _Reasoning:_ Chose cyanosis / AMS (late signs) → gap on the early-vs-late distinction.

### 42 · cTQWd0tGT8 · mc · Cardiology/Resus
**knowledge_gap** · _high_
- **Front:** What best describes PEA (pulseless electrical activity)?
- **Back:** Cardiac arrest *with* organized electrical activity but *no* mechanical output/pulse. (Asystole = no electrical activity / flatline.)
- _Reasoning:_ Picked "no electrical activity" ❌ — confused PEA with asystole → definition gap.

---

## Next step (your move)

Review each suggested label above. When you're ready, commit the real labels +
approved card text through the triage app (which writes `status: "triaged"`,
`label`, and `artifact` to `questions.json`); `generate.py` then formats the
three `out/` files. Nothing here has touched those files.
