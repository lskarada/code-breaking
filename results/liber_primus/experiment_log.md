# Liber Primus Cryptanalysis — Experiment Log

## Phase 0 — Ground-Truth Corpus, Prior-Art Audit & Blind Solved Calibration
- **Corpus:** Downloaded canonical `rtkd/iddqd` master transcription (`data/liber_primus/lp_master_rtkd.txt`), 73 content pages, 15,933 runes, exact 29 Futhorc characters (`U+16A0..U+16E1`), preserving `-` (word), `.` (clause), `/` (line), `&` (paragraph), `$` (segment), `%` (page).
- **Prior-Art Audit:** Written to `results/liber_primus/already_tried_audit.md`.
- **Key Mechanical Finding from Solved Calibration:** Verified directly on `P01–P02` (`DIVINITY`), `P12–P13` (`FIRFUMFERENFE`), and `P71` (`φ(p) = p-1`) that Cicada's `F`-interrupt is **plaintext-side** (`if pt == F: emit F without advancing key; accidental ct == F still advances key`). Built exact Viterbi DP interrupt decoder and passed 100% blind re-cracking on all encrypted solved pages (`P00`, `P01–P02`, `P04–P07`, synthetic reversed Atbash, `P12–P13`, `P71`) plus `1033` magic-square prime-sum check on `P03`.

## Phase 1 — Forensic Profiling & Section Prioritization
- Profiled all 73 content pages (17 solved + 56 unsolved LP2 pages = `12,956` runes, `2,928` words) across 11 unsolved sections; written to `results/liber_primus/forensic_profile.md` & `.json`.
- **Verified Primary Anomalies:**
  1. **Doublet Deficit:** `86/12,955` adjacent equal runes (`0.664%`, `0.193×` uniform, `Z = -17.37`), invariant across within-word (`0.628%`), across-word (`0.786%`), across-line (`0.675%`), across-page (`0/54`), modulo `m=2..29`, and rune identity; non-zero first differences `d=1..28` are uniform (`404..510`, mean `459.6`).
  2. **Word-Length Shift:** Unsolved LP2 has Mean WL `4.425` (Len-2 `15.9%`, Len-3 `24.8%`) vs solved LP1 `4.007` (Len-2 `24.2%`), matching 26-letter non-digraph English (`4.408`, L1 `0.111`) more closely than 29-rune digraph English (`0.184`).
  3. **Top-Ranked Sections by Exploitability:** `LP2_S09_SPIRAL_BR` (12.04), `LP2_S03_BRANCHES` (10.46), `LP2_S05_MOBIUS` (9.81), `LP2_S02_SPIRALS` (8.93), `LP2_S08_CUNEIFORM` (8.39), `LP2_S04_MOBIUS_SQ` (8.35), `LP2_S07_WING_TREE` (8.31), `LP2_S11_DEAD_TREE` (7.68), `LP2_S06_MAYFLY` (6.80), `LP2_S01_CROSSES` (6.71).

### Stream 2 (Cicada-29 Model): 2-Layer Compound Classical Sweeps (n_nulls=10)
- `stream2:cicada:LP2_S09_SPIRAL_BR`: evals=`4,198,050`, t=`0.1s`, best=`-6.4220` (4g=`-6.422`, wh=`0.01`, `kw_vig_ptDP_F`: `kw=UOW op=0 atb=0 int=F`) | nulls=10 mean=-6.363 Z=-1.21 p=1.0000
  - Preview: `EABBAELDEAN SNE CACH THNIA HSU NGPENGI NYSREOAI IYCFE DFTHTH TTHOTIIWEO FT EAIAU BHF OEIAGDPIA RNGL `
- `stream2:cicada:LP2_S03_BRANCHES`: evals=`4,198,050`, t=`0.1s`, best=`-6.3696` (4g=`-6.374`, wh=`0.03`, `math_ptDP_F`: `prime_gaps off=36 b=28 op=0 atb=0 int=F`) | nulls=10 mean=-6.372 Z=+0.03 p=0.5454
  - Preview: `OHNGAEMX JNG BUNGRWADO SDHFEAR OEED PR NIADLONDJ IDOEAAR SILC EOXP AEETHWOTTHEONG EAW ENHYS IEOPOHTH`
- `stream2:cicada:LP2_S05_MOBIUS`: evals=`4,198,050`, t=`0.1s`, best=`-6.4400` (4g=`-6.441`, wh=`0.01`, `lfsr2_mod29`: `c1=6 c2=8 x0=22 x1=11 op=1`) | nulls=10 mean=-6.399 Z=-0.73 p=0.8182
  - Preview: `RBSWAFLRAIRSA UTHOBGICIA M CSUYNG CABOEO CU PHIA JBD DYPOEOETH FSUGE AEACXYI HNGS ENB DII DEAEO CIAS`
- `stream2:cicada:LP2_S02_SPIRALS`: evals=`4,198,050`, t=`0.1s`, best=`-6.4085` (4g=`-6.411`, wh=`0.03`, `math_ptDP_F`: `prime_gaps off=6 b=0 op=0 atb=1 int=F`) | nulls=10 mean=-6.403 Z=-0.11 p=0.5454
  - Preview: `RS EOXCBOEIEAJGEOX HAEF NNTE FSTHETHOP MEFPCFY NPFDJCN EFEX DWEBIAD ETHGRWMNGCYTHY U XTHYTIAIGCH YEO`
- `stream2:cicada:LP2_S08_CUNEIFORM`: evals=`4,198,050`, t=`0.1s`, best=`-6.4695` (4g=`-6.473`, wh=`0.01`, `kw_vig_ptDP_F`: `kw=DECISIAN op=1 atb=1 int=F`) | nulls=10 mean=-6.361 Z=-1.70 p=0.9091
  - Preview: `OF AU THO FOYD ICT EORT BWTHJAX NNGRSU XTHTHEO EAW THOMUNGBH NGGWERHOEGF SXNGXUL AEOYOEDIA GON HEB N`
- `stream2:cicada:LP2_S04_MOBIUS_SQ`: evals=`4,198,050`, t=`0.1s`, best=`-5.8121` (4g=`-5.830`, wh=`0.03`, `kw_vig_ptDP_F`: `kw=OTHERWISE op=1 atb=0 int=F`) | nulls=10 mean=-5.912 Z=+1.25 p=0.1818
  - Preview: `TSJGDNG THAB OWIOE XCNGJYL POETY R UI NGO FOA EARTL YTHAM AMEPRYFI DEAUP GTJOET GYL THBFMA LG EAD HA`
- `stream2:cicada:LP2_S07_WING_TREE`: evals=`4,198,050`, t=`0.1s`, best=`-6.3911` (4g=`-6.391`, wh=`0.00`, `kw_vig_ptDP_F`: `kw=MEAT op=0 atb=1 int=F`) | nulls=10 mean=-6.349 Z=-0.71 p=0.7273
  - Preview: `MYW NGDWNTUMSFEALP NGDCL OUROXUN TEO SEAO ALF HEO AE XLI CLPW NGRWOEIOEH OW LRXICTGPI SUCW LA NOEU F`
- `stream2:cicada:LP2_S11_DEAD_TREE`: evals=`4,198,050`, t=`0.1s`, best=`-6.3789` (4g=`-6.385`, wh=`0.03`, `math_ptDP_F`: `primes_m2 off=18 b=28 op=0 atb=1 int=F`) | nulls=10 mean=-6.379 Z=+0.01 p=0.3636
  - Preview: `N EY EJBEOAHEAA HATHTSDH NGNT AEIEIUM W ILP YEAL LSSS AHMJX OMOE AE F YWAEPEACR NGF THTFU PSBUSEO YE`
- `stream2:cicada:LP2_S06_MAYFLY`: evals=`4,198,050`, t=`0.1s`, best=`-6.3373` (4g=`-6.342`, wh=`0.01`, `math_ptDP_F`: `prime_cumsum off=38 b=1 op=1 atb=1 int=F`) | nulls=10 mean=-6.381 Z=+0.70 p=0.3636
  - Preview: `OETHYNWNG YTHX EAAC PFIA PTHSMNGYGY ASTHGOX WF WFB HAEIA NGGNGWFAEP GAEIA GOYNUM PIAU OHEAFRWF HEORM`
- `stream2:cicada:LP2_S01_CROSSES`: evals=`4,198,050`, t=`0.1s`, best=`-6.2974` (4g=`-6.302`, wh=`0.01`, `math_ptDP_F`: `euler_phi_n off=0 b=0 op=2 atb=1 int=F`) | nulls=10 mean=-6.370 Z=+1.27 p=0.1818
  - Preview: `NOETGUTEAS RJ EAARAETHHALU THE CA WEC ELIAAMLRS XGXFMEDE TRO DJWC NGPYEATPAEEAM THISIACF ROCIFORUY M`
- `stream2:cicada:LP2_S10_RSA_RUNES`: evals=`4,198,050`, t=`0.1s`, best=`-5.9588` (4g=`-5.967`, wh=`0.03`, `kw_compound`: `kw=HAM mode=1 op=2 atb=0`) | nulls=10 mean=-5.923 Z=-0.39 p=0.6364
  - Preview: `I GH ISS FI CHRO EEWEODH OEP LAYJ OWN TIPC NGCCYWEA THBE HOTH WXFIA AECXEGD UCMOEO AG MEOEAHEAC UNGN`
- `stream2:cicada:PAGE_P15_LP2_00`: evals=`4,198,050`, t=`0.1s`, best=`-6.1627` (4g=`-6.163`, wh=`0.00`, `math_ptDP_F`: `euler_phi_n off=48 b=28 op=1 atb=0 int=F`) | nulls=10 mean=-6.285 Z=+2.08 p=0.0909
  - Preview: `M DNGET NXP THFENGXHENTH R DHDWIRN EX YINATBL YOIAGOEO GSW OEPS TNGTHC ERATEAIHNG RU EXFOI RYEOT OEC`
- `stream2:cicada:PAGE_P70_LP2_55`: evals=`4,198,050`, t=`0.1s`, best=`-5.2372` (4g=`-5.237`, wh=`0.00`, `autokey_pt`: `primer=T op=1 atb=1 ir=10`) | nulls=10 mean=-5.171 Z=-0.45 p=0.6364
  - Preview: `CIT XTHW NGSAPPW PI DILBRBI UDHUMIM IG FTWE BORNOETH EYRAIRTHJFXPPA MJ NOXEME NGEDTOT AEI NGC YSAIA `

### Stream 2 (No-Digraph-29 Model): 2-Layer Compound Classical Sweeps (n_nulls=10)
- `stream2:nodigraph:LP2_S09_SPIRAL_BR`: evals=`4,198,050`, t=`0.1s`, best=`-7.3673` (4g=`-7.371`, wh=`0.01`, `math_ptDP_F`: `prime_gaps off=10 b=1 op=1 atb=0 int=F`) | nulls=10 mean=-7.295 Z=-1.12 p=0.8182
  - Preview: `OIAFFEAHWS FSA MUSA HSI EODD IADEART DCDELUEA XCSFO IFXG ATWUAEBOE HA NIM FEOH SGLRMH LFU EBRWF ECT `
- `stream2:nodigraph:LP2_S03_BRANCHES`: evals=`4,198,050`, t=`0.1s`, best=`-7.2850` (4g=`-7.285`, wh=`0.00`, `math_ptDP_all29`: `primes off=6 op=1 int=E`) | nulls=10 mean=-7.294 Z=+0.16 p=0.4546
  - Preview: `AEOEUYD OW NYREMNEOF EOCDMLAE LEG HN GOOTYJDM OEEBDDB PHAS LOR YDSAOEHIAYT DH MYHYR LOHRJP IAHF NEO `
- `stream2:nodigraph:LP2_S05_MOBIUS`: evals=`4,198,050`, t=`0.1s`, best=`-7.3070` (4g=`-7.307`, wh=`0.00`, `math_ptDP_all29`: `totient_p off=11 op=2 int=E`) | nulls=10 mean=-7.279 Z=-0.33 p=0.6364
  - Preview: `EBENGWYOMPFSAEX GMILEOLHA Y TOEFRA YYTUL TE NIA WDEO XUOLLS NGCAAEJ FTAUJD GEU EOMI GWO SGNG ETPTHMO`
- `stream2:nodigraph:LP2_S02_SPIRALS`: evals=`4,198,050`, t=`0.1s`, best=`-7.3681` (4g=`-7.368`, wh=`0.00`, `math_ptDP_F`: `prime_gaps off=5 b=0 op=0 atb=1 int=F`) | nulls=10 mean=-7.298 Z=-1.07 p=0.9091
  - Preview: `GP XTUNGLHUPGHE GDR WJEX IABFLEOOES SYNGBCDY NPFDJCN EFEX DWEBIAF ETHTHHCBBIAARW OE EDEAEFHGOI EAH C`
- `stream2:nodigraph:LP2_S08_CUNEIFORM`: evals=`4,198,050`, t=`0.1s`, best=`-7.3738` (4g=`-7.379`, wh=`0.04`, `math_ptDP_F`: `prime_gaps off=28 b=28 op=1 atb=1 int=F`) | nulls=10 mean=-7.287 Z=-1.23 p=0.9091
  - Preview: `IX OD NGG FIPD FOED HJW PFBAYD NGMEAUEO IPEH DA CONSBIG EAGXORCEOPD YOMJAD AEIPLEM JAE ULI UWEA US W`
- `stream2:nodigraph:LP2_S04_MOBIUS_SQ`: evals=`4,198,050`, t=`0.1s`, best=`-6.8327` (4g=`-6.838`, wh=`0.08`, `math_railfence`: `primes_p1 off=2 rails=8 op=2 atb=1`) | nulls=10 mean=-6.778 Z=-0.35 p=0.6364
  - Preview: `LPSHOU HOE EANGFX WTHOYWC WRAP AE TA JIT PAAE XXIS ATHLI IFPSOEXWR XTHWT OEHENH WOEO NGOEYS MR POE J`
- `stream2:nodigraph:LP2_S07_WING_TREE`: evals=`4,198,050`, t=`0.1s`, best=`-7.1130` (4g=`-7.116`, wh=`0.01`, `math_ptDP_F`: `prime_cumsum off=64 b=28 op=0 atb=1 int=F`) | nulls=10 mean=-7.315 Z=+4.43 p=0.0909 **[FLAGGED FOR PHASE 3!]**
  - Preview: `YCN YOXBCOAAAXXE SWTHIA RUASAEEY WN NGGI PAEC EA S YYM YXGH GAEWIFRS NP LUBFEEOBBY PSNT RNG AEG DAFN`
- `stream2:nodigraph:LP2_S11_DEAD_TREE`: evals=`4,198,050`, t=`0.1s`, best=`-7.2973` (4g=`-7.303`, wh=`0.03`, `math_ptDP_F`: `primes_p1 off=34 b=0 op=2 atb=1 int=F`) | nulls=10 mean=-7.269 Z=-0.38 p=0.6364
  - Preview: `M HR EOMPTTHYRI AGWLNGWY NAEL JYEOERP R OXM HTA OFIAIA FCDRO IBX EU W XAEJDHTHU NF EALWG DSFDME ETR `
- `stream2:nodigraph:LP2_S06_MAYFLY`: evals=`4,198,050`, t=`0.1s`, best=`-7.2838` (4g=`-7.284`, wh=`0.00`, `math_ptDP_all29`: `totient_p off=12 op=1 int=E`) | nulls=10 mean=-7.301 Z=+0.41 p=0.3636
  - Preview: `OANIGP HOU PTN ICE YGEABFBUP LDCEAGP JS OENGM TDDEO AOENGENOEA DTHE FSHEAEO XMA YHFMLYF DFYH IEY IJ `
- `stream2:nodigraph:LP2_S01_CROSSES`: evals=`4,198,050`, t=`0.1s`, best=`-7.2724` (4g=`-7.273`, wh=`0.01`, `math_ptDP_F`: `totient_p off=51 b=0 op=0 atb=1 int=F`) | nulls=10 mean=-7.321 Z=+0.86 p=0.2727
  - Preview: `SMALYDIMU FW PULJSOIAEBW IAS HA FFAE LDUNTUDD SEAEFUATI JDX XMHS CDCIAEIAYEH NDEIACF AODYSUSEH THXSF`
- `stream2:nodigraph:LP2_S10_RSA_RUNES`: evals=`4,198,050`, t=`0.1s`, best=`-6.8509` (4g=`-6.851`, wh=`0.00`, `math_ptDP_all29`: `totient_p off=8 op=0 int=A`) | nulls=10 mean=-6.787 Z=-0.43 p=0.7273
  - Preview: `WNGEO IFEAM ILDJFEOHA TGA DUEAPIWEG LDBI AEORPAETR CEL S THFMLFPCL ESW ARRYYOEIA EPTH ISA YNEB AOEG `
- `stream2:nodigraph:PAGE_P15_LP2_00`: evals=`4,198,050`, t=`0.1s`, best=`-6.9872` (4g=`-6.987`, wh=`0.00`, `math_ptDP_F`: `euler_phi_n off=48 b=28 op=1 atb=0 int=F`) | nulls=10 mean=-7.140 Z=+1.34 p=0.1818
  - Preview: `M DNGET NXP THIAMHFWACF R DHDWIRN EX YINATBL YOIAGOEO GSW OEPS TNGTHC ERATEAIHNG RU EXFOI RYEOT OECF`
- `stream2:nodigraph:PAGE_P70_LP2_55`: evals=`4,198,050`, t=`0.1s`, best=`-6.0581` (4g=`-6.058`, wh=`0.00`, `math_ptDP_F`: `euler_phi_n off=36 b=1 op=2 atb=1 int=F`) | nulls=10 mean=-5.950 Z=-0.57 p=0.7273
  - Preview: `U TTEAL FO WT ITHANAU YDSUTHI HG GOODSJDSEAEECN GAWWBY IPIE NS WRIMBOTH GMTHEWFU GG LFSWYG MOI JTHY`

### Stream 3 (Cicada-29 Model): Joint PT-MCMC Polyalphabetic + All-29 Interrupt-Rune Sweeps (P=2..60, n_nulls=5)
- `stream3:cicada:LP2_S09_SPIRAL_BR`: evals=`32,346,829`, t=`4.9s`, best=`-5.1170` (4g=`-5.117`, wh=`0.01`, `pt_mcmc_poly`: `P=60 adv=1 ir=0 op=0 key=XNTNGNNRUIGAETWIATHIAEAJNMAIAIARMEODNGEBONNGNXEAOENFDLFAGLGFOWITTHAEWHNDYIR`) | nulls=5 mean=-5.090 Z=-0.50 p=0.6667
  - Preview: `FAI IXXTR DOHUNG CUUL BIM USERF SCOEA THT EAUPXMAYANGEDI THFIA FAT II SREAS JRNBAERE FAENGGMU IXA DN`
- `stream3:cicada:LP2_S03_BRANCHES`: evals=`32,349,434`, t=`5.6s`, best=`-5.1073` (4g=`-5.110`, wh=`0.01`, `pt_mcmc_poly`: `P=60 adv=0 ir=-1 op=1 key=HAEIAFAATNBNGMXTHAMOSIUSHXTHDIOECEOCOECLNGTUGBIUBNGORWTLAEFFGWYTHIASIAGPHE`) | nulls=5 mean=-5.048 Z=-1.11 p=0.8333
  - Preview: `DSPI DIYRSHTY RSO RU YYE CNORETLNGR UARE CUX THMNGD EP NGJ EOYEPER IAT THENLEASU NNGS TODO GSW AGNLI`
- `stream3:cicada:LP2_S05_MOBIUS`: evals=`32,357,983`, t=`5.9s`, best=`-5.0203` (4g=`-5.023`, wh=`0.02`, `pt_mcmc_poly`: `P=60 adv=2 ir=0 op=0 key=OEHUSSMEEARLETHTAAEAEIARUGNOGTAWLRIABCUOEFEUMATEOOGFLPEJHGCDWDDNGCHEOAC`) | nulls=5 mean=-5.055 Z=+0.56 p=0.3333
  - Preview: `AESDIUPIMADTYF HIANUCRAEI L FDIFTH LOFFA NR YAEC NGSC EUSPYO GTHELY NIRRAS NTIA CLP NEOE SEG ONNHEHM`
- `stream3:cicada:LP2_S02_SPIRALS`: evals=`32,322,180`, t=`5.9s`, best=`-5.0410` (4g=`-5.042`, wh=`0.01`, `pt_mcmc_poly`: `P=56 adv=0 ir=-1 op=1 key=HYSEATMIAEOJYBOJTFHEUOEJWDSNGWBAELWTEOWSEMBITHXOEPDDBNXHFCSHNGXRAE`) | nulls=5 mean=-5.047 Z=+0.07 p=0.5000
  - Preview: `BS OLAXAEAESSUEO FEAS OBEC IXLODSH ELIWAHB CILSTAC SAAEW GYRLXT RUDSHUBWNTYI L WTHMYERPER WI NGIST E`
- `stream3:cicada:LP2_S08_CUNEIFORM`: evals=`32,330,616`, t=`6.0s`, best=`-5.0788` (4g=`-5.084`, wh=`0.04`, `pt_mcmc_poly`: `P=60 adv=2 ir=0 op=0 key=TWELDLGTHJNGJXAILWSASGAIANRMEOILBPOWOGUCAEEOTAEAEIAGTXIAEOEOMAEUDOEBIWBEOEEO`) | nulls=5 mean=-5.040 Z=-0.91 p=0.8333
  - Preview: `OI LB EO THBNE BAS SIAD UWYNEI EAHSTS OOTHE OR ERIALFCI NRNEOSONHE JTHETHAEAE CTHTHEOF PTOE SAS OPP `
- `stream3:cicada:LP2_S04_MOBIUS_SQ`: evals=`32,336,389`, t=`1.4s`, best=`-2.6467` (4g=`-2.669`, wh=`0.11`, `pt_mcmc_poly`: `P=60 adv=2 ir=0 op=0 key=PGCEAYMJTHFCGTCMEOTHLEOMBLXSBEWAEPILMMOMSOEPPGGIAUMFMJEXSGFEAOEFLEXYSI`) | nulls=5 mean=-2.753 Z=+2.30 p=0.1667
  - Preview: `TASL IANSLA SACR SE SERIR MTAP RESTS ITANDEA RSWEH APHTHEB LIM AGI LEEPERABL ICESSER OYE DHESS TUETO`
- `stream3:cicada:LP2_S07_WING_TREE`: evals=`32,378,566`, t=`6.0s`, best=`-5.0279` (4g=`-5.033`, wh=`0.02`, `pt_mcmc_poly`: `P=60 adv=0 ir=-1 op=0 key=UNNTHJXSTCMDWDEOTHAETHTHNROOAETHPFXEAMINGSFNHXTLNGFSTHSAEBSIAXHXILEAFTAEEML`) | nulls=5 mean=-5.032 Z=+0.22 p=0.5000
  - Preview: `ERB ERENNOUACTWE APOR CCOCAEAU OU RUN THEU BS Y CNGTH EBCN FLEACLOS EP AFJOTIASAL NNOEE IAU AIAN CIT`
- `stream3:cicada:LP2_S11_DEAD_TREE`: evals=`32,299,631`, t=`6.1s`, best=`-5.0261` (4g=`-5.029`, wh=`0.01`, `pt_mcmc_poly`: `P=56 adv=0 ir=-1 op=1 key=DSJAEAIAEADIAFMGUWOYOEDAEEAYIRWPTDSEAUAEHTHTHEOEOSOEOSJOEOEAOEIAHOEFCEAGAAWL`) | nulls=5 mean=-5.076 Z=+0.86 p=0.5000
  - Preview: `I SNG ORSMULBC NCOENREG IAAR OBUNCC T SITH FFIA ISAE PTHSOB OIAI AW I EOUJOFE ST BNGBNG PLEAAUL REW `
- `stream3:cicada:LP2_S06_MAYFLY`: evals=`32,363,620`, t=`6.2s`, best=`-5.0168` (4g=`-5.020`, wh=`0.02`, `pt_mcmc_poly`: `P=60 adv=5 ir=-1 op=0 key=AUGEOWEOGHGDPNEOSTHTLSAJENGDUDDAEFNGFIFXJEADRTIAEEODAENNOEDMYAEILLEAAHIAOJ`) | nulls=5 mean=-5.035 Z=+0.44 p=0.5000
  - Preview: `GD UNEATHBIA RDY ORTHHI HLLXASAEIA EBT WEAR GEBTSNO BLOSO NTHLEG FOCDAED AWIGND FINI DAIAH NATHW XEY`
- `stream3:cicada:LP2_S01_CROSSES`: evals=`32,345,393`, t=`6.3s`, best=`-5.0109` (4g=`-5.016`, wh=`0.02`, `pt_mcmc_poly`: `P=60 adv=3 ir=-1 op=0 key=GNGDTHCNGAENTPYEXEAEACJOECRRWRLSNGXYBNIPMUEWJCMIULPEAUNRCXIAIUMNXOETEOIEA`) | nulls=5 mean=-5.043 Z=+0.45 p=0.5000
  - Preview: `NTAUUIATHL EAPNGOL AEMEOD AMY DOEE EOFOEEAEIJMCBY THNGSAI DLNGE ORM JOEA PTWR TOF MYLIUS BOSIRTEAINR`
- `stream3:cicada:LP2_S10_RSA_RUNES`: evals=`32,337,905`, t=`1.4s`, best=`-2.6938` (4g=`-2.758`, wh=`0.16`, `pt_mcmc_poly`: `P=60 adv=0 ir=-1 op=0 key=WERNGIWYTTIABJNEAWTFDUTHOEYIASIATDEODTHNDNGEODAYOEUOELPFXSFEATHUEOMERTHFAIRHAE`) | nulls=5 mean=-2.757 Z=+0.91 p=0.3333
  - Preview: `L FW HIS PE DDEL ITEMAC EH AUED DOH RODTH ATBUON THEB OUT TOTHI TDUBIT SUNBE TU SDOMOT ILY THINCETH `

### Stream 3 (No-Digraph-29 Model): Joint PT-MCMC Polyalphabetic + All-29 Interrupt-Rune Sweeps (P=2..28, n_nulls=5)
- `stream3:nodigraph:LP2_S09_SPIRAL_BR`: evals=`25,076,992`, t=`4.9s`, best=`-6.3975` (4g=`-6.404`, wh=`0.04`, `pt_mcmc_poly`: `P=27 adv=2 ir=0 op=0 key=LEAMFOEBEDOEOIAMDXFTHWLPTHNAGNXFD`) | nulls=5 mean=-6.380 Z=-0.24 p=0.6667
  - Preview: `FEL WGUHM ULJEAE EXOT NUS EUNGAEF IICA OG YRFEISOXOEADT THFL EAAN HR IAHGO WBYIAFUG TNGWFHEO FAJ RPW`
- `stream3:nodigraph:LP2_S03_BRANCHES`: evals=`25,091,214`, t=`5.4s`, best=`-6.3134` (4g=`-6.314`, wh=`0.01`, `pt_mcmc_poly`: `P=27 adv=2 ir=0 op=0 key=DSDRIOETHBSEOTLEOHJHGOEDEDEOTEEOM`) | nulls=5 mean=-6.392 Z=+1.38 p=0.3333
  - Preview: `LALS LNGBBTUTY SUC LH ISO XJTOODAYS IAGGI NEOG OREJ AH RM UCPIABM IPO GOONGIEOA YTY UCIU ALG ECRIOWG`
- `stream3:nodigraph:LP2_S05_MOBIUS`: evals=`25,079,557`, t=`5.4s`, best=`-6.4685` (4g=`-6.470`, wh=`0.01`, `pt_mcmc_poly`: `P=28 adv=1 ir=0 op=0 key=RWMNGWUNNGRWAEEABFBANGBXPIBBRGIANGN`) | nulls=5 mean=-6.398 Z=-1.12 p=1.0000
  - Preview: `XTCRNTHMYAWNFEA OGIWNGLEN G EGEANU SYISR AO GCL NGE RWIANER OYXHO EOIAFRFX BRP GNGP SGR YNGJ GIADFNG`
- `stream3:nodigraph:LP2_S02_SPIRALS`: evals=`25,039,108`, t=`5.2s`, best=`-6.4443` (4g=`-6.445`, wh=`0.01`, `pt_mcmc_poly`: `P=27 adv=2 ir=0 op=0 key=EALTHEJATHEORWXNWWAMJFTTHMNMAEJTR`) | nulls=5 mean=-6.398 Z=-0.54 p=0.6667
  - Preview: `NGL IMIIFRNGRTHCU NGO RPBR WFCIUCC HNALGRAE UCMIGEOI ONTI TSXFUO OERTMYCLYAFLC B YIEEASBYHX WI FBEO `
- `stream3:nodigraph:LP2_S08_CUNEIFORM`: evals=`25,069,720`, t=`5.5s`, best=`-6.4416` (4g=`-6.445`, wh=`0.02`, `pt_mcmc_poly`: `P=28 adv=2 ir=0 op=0 key=MHISDTWTAESDNGTDWRFUSANGIANRMEONGP`) | nulls=5 mean=-6.377 Z=-1.52 p=1.0000
  - Preview: `FN EAOE EW UOAA CBD THJY TUYLNGI EAHSTR IUWJ AP HIATLYIAX EHHAFULCP SCOLDD LGUOCU YEG OEMG JOE SW CU`
- `stream3:nodigraph:LP2_S04_MOBIUS_SQ`: evals=`25,086,009`, t=`1.3s`, best=`-3.9944` (4g=`-4.008`, wh=`0.05`, `pt_mcmc_poly`: `P=28 adv=2 ir=0 op=0 key=RAEPFEODTHGXIACRYIAEOCNGCFSMRWOEHOELU`) | nulls=5 mean=-4.047 Z=+0.40 p=0.3333
  - Preview: `FYAG ATOLE GOTC HO CRAFT ISLY SOOFO ICITFX XCEEF ANDCIT ROF ULM NJTDIINDH OICEOFF ERM GTISEO SHHERIN`
- `stream3:nodigraph:LP2_S07_WING_TREE`: evals=`25,088,775`, t=`5.7s`, best=`-6.4492` (4g=`-6.451`, wh=`0.01`, `pt_mcmc_poly`: `P=27 adv=1 ir=0 op=0 key=CDRISOETPWXHNRREMJBOIAIEAOEGAEOL`) | nulls=5 mean=-6.401 Z=-0.69 p=0.8333
  - Preview: `XMOE IFIHEOUGIOGSTH URBI JIAWHNGPE YF EBY WOB NF F EEAD ASTT IAANTUWY TAE AFSHFDTHSF OEBM GO FND HFI`
- `stream3:nodigraph:LP2_S11_DEAD_TREE`: evals=`25,101,254`, t=`6.2s`, best=`-6.4144` (4g=`-6.419`, wh=`0.02`, `pt_mcmc_poly`: `P=28 adv=2 ir=0 op=0 key=EIOLCOEAEMJIIAMOEXHIAAENAFUEASBOTPNG`) | nulls=5 mean=-6.403 Z=-0.26 p=0.8333
  - Preview: `A MT UMMPOAETHT WOFSAHH ORNG HUEUAC W AIL BYJ GWNR UDOST IAEAH ES E BIBICDI ME LEOGP MPBALAE RRB SG `
- `stream3:nodigraph:LP2_S06_MAYFLY`: evals=`25,085,892`, t=`6.1s`, best=`-6.4075` (4g=`-6.408`, wh=`0.01`, `pt_mcmc_poly`: `P=26 adv=2 ir=0 op=0 key=EOGIANJLOETHMLGNJEOMIASEAAEUIAIRIAOS`) | nulls=5 mean=-6.406 Z=-0.02 p=0.6667
  - Preview: `EE NEOADUR LYR OCCLEA PWMASYSU NAEF UIU AHAEAWBL EOAEEXB BEARYU PERTMYH AEOEWPMO CLNP MAXE FMMS EADA`
- `stream3:nodigraph:LP2_S01_CROSSES`: evals=`25,060,564`, t=`5.9s`, best=`-6.3893` (4g=`-6.391`, wh=`0.01`, `pt_mcmc_poly`: `P=28 adv=2 ir=0 op=0 key=HHAEWBXEATGTHIARMODJOECBTOEMYLPEAPO`) | nulls=5 mean=-6.402 Z=+0.22 p=0.5000
  - Preview: `WFOEAEECEAP NALBS EABAO ADG IMC ECHRNGWXTORT INFHR RIAGR THAR AAN CAGU EII IMRWES TYIFJOBWELT RO FX `
- `stream3:nodigraph:LP2_S10_RSA_RUNES`: evals=`25,085,654`, t=`1.5s`, best=`-4.1239` (4g=`-4.131`, wh=`0.05`, `pt_mcmc_poly`: `P=28 adv=0 ir=-1 op=1 key=NGGCYNTAEGXIOELXCGMIAHIAEAIAPWNXGJA`) | nulls=5 mean=-4.020 Z=-1.29 p=1.0000
  - Preview: `D BD YED SU RETE AMIPON HE ISLF OETN HAID HUTUHH SOI LLM ENGE IOFFID EILDP IF TREAUT SPU CHEAPLE DHR`

### Stream 1 Chunk D1 (Cicada-29): Interrupt-Aware Running-Key & Thematic Corpus Sweep (58 streams, 22.96M runes, Top 6 sections)
- `stream1:cicada:LP2_S09_SPIRAL_BR`: evals=`1,456,595,244`, t=`39.8s`, best=`-5.9487` (4g=`-5.954`, wh=`0.05`, `rk_wordstart_ptDP29`: `corp=beowulf__nodig off=108803 atb=1 op=1 int=E`) | nulls=1 mean=-5.862 Z=+0.00 p=1.0000
  - Preview: `MECLNGGNAE YEH URAI TYI GUN FULUM IANLWARS ONNGRE LXCC EODMSFYEEO XP JAF EOHF AESOETHEU ADD LEAFN SS`
- `stream1:cicada:LP2_S03_BRANCHES`: evals=`1,456,601,856`, t=`37.4s`, best=`-5.8723` (4g=`-5.874`, wh=`0.02`, `rk_wordstart_ptDP29`: `corp=beowulf__cic29 off=162926 atb=0 op=0 int=E`) | nulls=1 mean=-5.882 Z=+0.00 p=0.5000
  - Preview: `PAYE XRIMUHAOE LXM YM YDI FRISTOATHS LATF LAS YJSC SO BL SHEOUBW ITD ETEPHEAT NNO MBEOP XIAEA XNGGUR`
- `stream1:cicada:LP2_S05_MOBIUS`: evals=`1,456,599,420`, t=`37.6s`, best=`-5.8990` (4g=`-5.902`, wh=`0.04`, `rk_wordstart_ptDP29`: `corp=pg3600_Montaigne_Essays_Cotton_1685__nodig off=1415778 atb=1 op=1 int=E`) | nulls=1 mean=-5.910 Z=+0.00 p=0.5000
  - Preview: `NPF ATO DOF FOESCM TSBABIS RWG LLEU EUIN TAUAIA BEOROE GTHG YAEC DBOEEPWAGORIAT UAP UAFS AETHIAWEGNG`
- `stream1:cicada:LP2_S02_SPIRALS`: evals=`1,456,598,028`, t=`36.9s`, best=`-5.8921` (4g=`-5.910`, wh=`0.09`, `rk_wordstart_ptDP29`: `corp=poe_gold_bug__cic29 off=107451 atb=1 op=1 int=U`) | nulls=1 mean=-5.927 Z=+0.00 p=0.5000
  - Preview: `APO TO LNGE NSNGA FF ABL ACLUILIPOEMAEW OL IAEWAFEA AEPTLOY OML EDNG DIANGTH TFNGMIF W EOAW ALL ABOE`
- `stream1:cicada:LP2_S08_CUNEIFORM`: evals=`1,456,597,680`, t=`40.1s`, best=`-5.8656` (4g=`-5.866`, wh=`0.00`, `rk_wordstart_ptDP29`: `corp=dhammapada__nodig off=5021 atb=1 op=1 int=L`) | nulls=1 mean=-5.857 Z=+0.00 p=1.0000
  - Preview: `BG OL FS LEYR SIW MYG URYEARL LGENN GOBU YTH MIRSBPU IEOPOOXSYL ELLOENO TNEOEXO AIE OTHJ EAOER LO LT`
- `stream1:cicada:LP2_S04_MOBIUS_SQ`: evals=`1,457,156,016`, t=`41.6s`, best=`-5.4993` (4g=`-5.499`, wh=`0.00`, `rk_char_noskip`: `corp=kjv_bible__nodig off=1018349 kdir=0 atb=0 op=2`) | nulls=1 mean=-5.394 Z=+0.00 p=1.0000
  - Preview: `ONSTEAU TSNG LEUEO MYEAAHL NGRYY IA ES ETI DAES TOESU NGAFTH ERFLUXLU RDNY MBAEEI OOEM AGASA REA AE `

### Stream 1 Chunk D2 (Cicada-29): Remaining 5 Sections + P70 (58 streams, 22.96M runes)
- `stream1:cicada:LP2_S07_WING_TREE`: evals=`1,456,597,680`, t=`39.6s`, best=`-5.8363` (4g=`-5.841`, wh=`0.04`, `rk_char_ptDP_F`: `corp=marcus_aurelius__nodig off=210219 kdir=1 atb=1 op=0 int=F`) | nulls=1 mean=-5.941 Z=+0.00 p=0.5000
  - Preview: `OEWAE IANIDBCMGISCA ROCW ORNGISTHY LI MIAN ODEA FA S XITH HEOMS AGWUPTHF NI GNWFXTPFE DOESS AG MUN U`
- `stream1:cicada:LP2_S11_DEAD_TREE`: evals=`1,456,599,072`, t=`39.3s`, best=`-5.8933` (4g=`-5.893`, wh=`0.00`, `rk_wordstart_ptDP29`: `corp=dhammapada__cic29 off=12363 atb=0 op=1 int=E`) | nulls=1 mean=-5.731 Z=+0.00 p=1.0000
  - Preview: `SEL ITU ONIALEL JOE SEILOEUE BALINCB REA HEOPL NECEOMOE TGABTHLRYMFEMB NI IIAPTHE MEONDUTH GO NGB TH`
- `stream1:cicada:LP2_S06_MAYFLY`: evals=`1,456,599,420`, t=`36.5s`, best=`-5.9205` (4g=`-5.925`, wh=`0.04`, `rk_wordstart_ptDP29`: `corp=plato_symposium__nodig off=12467 atb=0 op=1 int=E`) | nulls=1 mean=-5.972 Z=+0.00 p=0.5000
  - Preview: `HMTOXF IGO UID RUG WIADAEAPCC AGUINIA NS UDR OBAL JJEWGUD OUE OCJPOT IAEP YPTDCBEA OISE BES ENG UPIB`
- `stream1:cicada:LP2_S01_CROSSES`: evals=`1,456,600,464`, t=`38.9s`, best=`-5.8496` (4g=`-5.852`, wh=`0.04`, `rk_wordstart_ptDP29`: `corp=pg3600_Montaigne_Essays_Cotton_1685__nodig off=2211291 atb=1 op=2 int=L`) | nulls=1 mean=-5.807 Z=+0.00 p=1.0000
  - Preview: `AIMSIDAEJL MR EUDLEULOESY AN SL OAN FEAREMALG TGPAFOEEON NPL NGPIOE AFYERFNIASOE ELBMLE HRAEJHOHDU O`
- `stream1:cicada:LP2_S10_RSA_RUNES`: evals=`1,457,157,876`, t=`40.4s`, best=`-5.4425` (4g=`-5.446`, wh=`0.03`, `rk_wordstart_ptDP29`: `corp=nietzsche_zarathustra__cic29 off=119288 atb=0 op=0 int=A`) | nulls=1 mean=-5.451 Z=+0.00 p=0.5000
  - Preview: `R STH JOR FE IETHAE TEANBAM AU DRBS GONG AEGSA ORCAUO AMM PHH XIANGH FOEEIACR PGONTH AG RICTYY RGN E`
- `stream1:cicada:PAGE_P70_LP2_55`: evals=`1,457,614,236`, t=`39.1s`, best=`-4.6039` (4g=`-4.618`, wh=`0.06`, `rk_wordstart_ctskip29`: `corp=kjv_bible__nodig off=1111930 atb=0 op=2 int=E`) | nulls=1 mean=-4.556 Z=+0.00 p=1.0000
  - Preview: `FENG SYT APEXIE THW HERURBE EECYGEN ED CHIW DJJFNGE GEAFMAERPNRSBEA RO SOUNOEO WONARU ER TO RHEC A`

### Stream 1 Chunk D3 (No-Digraph-29): Top 6 Sections Running-Key Sweep (58 streams, 22.96M runes)
- `stream1:nodigraph:LP2_S09_SPIRAL_BR`: evals=`1,456,595,244`, t=`38.5s`, best=`-6.7843` (4g=`-6.787`, wh=`0.02`, `rk_wordstart_ptDP29`: `corp=art_of_war__nodig off=155030 atb=0 op=1 int=O`)
  - Preview: `IRN YUXTE RMBGO GNOR MAEC SMYBE PXGN IS OCTAHEOEOEOEPYA CFT AUG EAB BURW AELRCHCB CDRTHMEA XEOY EAAM`
- `stream1:nodigraph:LP2_S03_BRANCHES`: evals=`1,456,601,856`, t=`37.1s`, best=`-6.8214` (4g=`-6.821`, wh=`0.00`, `rk_wordstart_ptDP29`: `corp=marcus_aurelius__cic29 off=178705 atb=1 op=1 int=S`)
  - Preview: `ARSE NSAICSYS BCL IR SIL TDIENBUTT YPBX OWB ODHAE AET MW IDDWYC LRH EMEAPBIF NIAO SSTE CBJ GSOEFIBFC`
- `stream1:nodigraph:LP2_S05_MOBIUS`: evals=`1,456,599,420`, t=`38.1s`, best=`-6.8868` (4g=`-6.887`, wh=`0.00`, `rk_wordstart_ptDP29`: `corp=kjv_bible__cic29 off=1651466 atb=0 op=1 int=A`)
  - Preview: `NED UIN OON HNGLLP OFURHGC POH ASEU ATBA TNAWEO XNMJ OSR WWX YAEOBOEBPIAHMEIA BIA HNRS LULBANACNCG E`
- `stream1:nodigraph:LP2_S02_SPIRALS`: evals=`1,456,598,028`, t=`36.8s`, best=`-6.7393` (4g=`-6.743`, wh=`0.02`, `rk_wordstart_ptDP29`: `corp=emerson_essays_2__nodig off=206918 atb=1 op=1 int=E`)
  - Preview: `APO RA RAD MCUS LNG XYM MYHCHCHOUCNE SI GOANII SEAWLOG PEG FHR SEDA PWIAUAN W LRG IEAC RYWA DH XP LD`
- `stream1:nodigraph:LP2_S08_CUNEIFORM`: evals=`1,456,597,680`, t=`39.2s`, best=`-6.8869` (4g=`-6.893`, wh=`0.03`, `rk_wordstart_ptDP29`: `corp=dante_inferno__cic29 off=191772 atb=1 op=0 int=T`)
  - Preview: `SEA NCPUY GWD YBN YYGP TI NUMBID EJA SEA PSU MAFAE AEUJNL OOCCHDGOEPN ONGNGTI HI SHR YOAEGTOEO NIE I`
- `stream1:nodigraph:LP2_S01_CROSSES`: evals=`1,456,600,464`, t=`35.8s`, best=`-6.8682` (4g=`-6.869`, wh=`0.02`, `rk_char_ptDP_F`: `corp=pg3600_Montaigne_Essays_Cotton_1685__cic29 off=1626179 kdir=0 atb=0 op=2 int=F`)
  - Preview: `HALSRMNA CHOOS UIEP DRH IRU GOAUSETLWEM ULLGU NUIY LPN HNU GDDEO OESO FGEUIF OIHNINBXNML YTH NGN ITH`

### Stream 4 (Cicada-29): Contrarian Sweeps (Prime-Weight, Exhaustive 2x2 Hill, Quad Trithemius, 5x6 Playfair, Markov Autokey, Diff-1, Embedded/Inter-Page Chains, n_nulls=10)
- `stream4:cicada:LP2_S09_SPIRAL_BR`: evals=`2,385,243`, t=`0.2s`, best=`-5.7052` (4g=`-5.709`, wh=`0.01`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=EATHARBHNGHUIADDAEHNG`) | nulls=10 mean=-5.615 Z=-1.34 p=0.8182
  - Preview: `UWS ONGNIR SLWET SHEOT AEIO RJXWY NGJTE TO METEEOEHFCTUM WOR CBH SH CROEI JOHSEATN YXNGMDA NGLS FIUP`
- `stream4:cicada:LP2_S03_BRANCHES`: evals=`2,385,360`, t=`0.2s`, best=`-5.5822` (4g=`-5.588`, wh=`0.03`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=FRDEAOEAHAEREWIIAAE`) | nulls=10 mean=-5.641 Z=+0.80 p=0.2727
  - Preview: `XNGIT TITLESSAE OUN TS AYR JEACAEDERBO ILIT RAO EATHFM UL EA UNSPAT UTE WEOYEORG RAI CHCE URN NGEGSP`
- `stream4:cicada:LP2_S05_MOBIUS`: evals=`2,385,192`, t=`0.2s`, best=`-5.6482` (4g=`-5.648`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=SNGNGWOEEDESEOEOIIIJ`) | nulls=10 mean=-5.643 Z=-0.06 p=0.6364
  - Preview: `OPNDBIAWAENGFHJW GIFHERMX S DIGTO MAEGWN LI MRA OYNG SFAEGAEU SJEANO EXCNIC EOWN XLC EABE RGM ASMAOH`
- `stream4:cicada:LP2_S02_SPIRALS`: evals=`2,387,523`, t=`0.2s`, best=`-5.6243` (4g=`-5.624`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=UEOAUPIEOAEELIAINGAERH`) | nulls=10 mean=-5.612 Z=-0.15 p=0.7273
  - Preview: `MH GAFOXELAWBTH EOIP NGSAEU WTHOSBEM BUUHFIT LARBHHN MOEL YIHREAP ROMSOUJUUEYL AE JHHWONNGWG EL YSST`
- `stream4:cicada:LP2_S08_CUNEIFORM`: evals=`2,384,568`, t=`0.2s`, best=`-5.5203` (4g=`-5.520`, wh=`0.00`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=RUFSWBWDITSDIAL`) | nulls=10 mean=-5.629 Z=+1.81 p=0.0909
  - Preview: `SY NGP YD WBLO OTO AEJ SFOSLU MBWFEA WOEDG OM FORONDL UGNEOUSPJI CSOEYAA SOFLED TWX SML MNGM FR AGGD`
- `stream4:cicada:LP2_S04_MOBIUS_SQ`: evals=`2,387,757`, t=`0.1s`, best=`-4.7891` (4g=`-4.793`, wh=`0.05`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=NGNGOOOURAYUEABTTHHTH`) | nulls=10 mean=-4.899 Z=+1.05 p=0.3636
  - Preview: `HNTAE THODUC AJOU DB XFSIE SMCAE ATHTUN OYGGNIA NEALFA JLXTME THPE RTHF URTIARYIFM ISCOUNGO DIAE LGD`
- `stream4:cicada:LP2_S07_WING_TREE`: evals=`2,385,757`, t=`0.2s`, best=`-5.6833` (4g=`-5.688`, wh=`0.01`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=EOSGAEGRCAEWHSXNF`) | nulls=10 mean=-5.660 Z=-0.33 p=0.6364
  - Preview: `WHW IAEPTCCREONENE XEDTH NGDTHBEAH WEO JTHP LAB IH G RTHR OESEEA GOEXEROEU CW OUIAELGOEPF PYSL AM OB`
- `stream4:cicada:LP2_S11_DEAD_TREE`: evals=`2,385,395`, t=`0.2s`, best=`-5.6304` (4g=`-5.640`, wh=`0.04`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=AFPGOEWEOROTHSCDCL`) | nulls=10 mean=-5.654 Z=+0.43 p=0.4546
  - Preview: `E TG AEIIXNJED YDARHTP YFAE WYSALEA A NPIA DEATH XEUT THINBT SDEA LJ N YAEOSUOL OR TDOU RYUGFL EXA P`
- `stream4:cicada:LP2_S06_MAYFLY`: evals=`2,385,422`, t=`0.2s`, best=`-5.7243` (4g=`-5.724`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=AXTHEANXIXIALXNGIAEOUF`) | nulls=10 mean=-5.589 Z=-0.90 p=0.8182
  - Preview: `GN ISCDEAIA GTH IGENGT WOEWJHNTHA SHT OOM AOEDEADEON ICNCL OORSF ARASTAL EADEADU NGROW PNGAP METT EO`
- `stream4:cicada:LP2_S01_CROSSES`: evals=`2,387,793`, t=`0.2s`, best=`-5.6450` (4g=`-5.651`, wh=`0.06`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=OEDEJTHTNEOETHCXYNGTHM`) | nulls=10 mean=-5.648 Z=+0.05 p=0.4546
  - Preview: `OEEANGOUYEAM YNTET CWCY IOEF HMP ALTCOEDSBHES MCHBEO DLMP UWF UNIA EAHDS TYW TWYFATH PHIMAGEESIA YG `
- `stream4:cicada:LP2_S10_RSA_RUNES`: evals=`2,386,472`, t=`0.1s`, best=`-4.6689` (4g=`-4.689`, wh=`0.08`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=OGFBIAFNRIXJMTINGA`) | nulls=10 mean=-4.861 Z=+1.79 p=0.0909
  - Preview: `A XOE UOETH HL AYOG USESSIA LO NINE THPU ADED EOTSASI EST OGL AUOS XOEODRD YREAPI LEO NNONEAR PEOH T`
- `stream4:cicada:PAGE_P15_LP2_00`: evals=`2,388,191`, t=`0.2s`, best=`-5.4526` (4g=`-5.453`, wh=`0.00`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=DGAIAOEHIOTHERTHLG`) | nulls=10 mean=-5.412 Z=-0.38 p=0.7273
  - Preview: `NGTSTICIAEA POEBUOE LSEA GEO FOL ECTMUYUAFEU IAPHSB RESA NND ILI MATP USP JOWTEAS CAUANSFEAUTE UE UO`
- `stream4:cicada:PAGE_P70_LP2_55`: evals=`2,388,624`, t=`0.1s`, best=`-3.5751` (4g=`-3.579`, wh=`0.06`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=LTHBIAGJNGJOWOENGLOE`) | nulls=10 mean=-3.695 Z=+0.98 p=0.2727
  - Preview: `U THGOEL YI STH ERTHYSO THIEATGR AD GENDOENTIETHWI RESEOAD YETA UA EHEESFE IGATHTHIS AN NTEBAT ESTH `

### Stream 4 (No-Digraph-29): Contrarian Sweeps (n_nulls=10)
- `stream4:nodigraph:LP2_S09_SPIRAL_BR`: evals=`2,387,039`, t=`0.2s`, best=`-6.2230` (4g=`-6.226`, wh=`0.01`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=XXATHSXIAOEIAEAEOOHEHNG`) | nulls=10 mean=-6.325 Z=+0.95 p=0.2727
  - Preview: `SAS CDORM EMENO SHEOU PIC GCHOEF LOEWC TO MORELATHDLMFU IAMR CBOE OH WGTR YGWYMON YXGWDY DXN SPFA RG`
- `stream4:nodigraph:LP2_S03_BRANCHES`: evals=`2,384,815`, t=`0.2s`, best=`-6.2663` (4g=`-6.267`, wh=`0.02`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=FROTAYSRHRMFLTCE`) | nulls=10 mean=-6.325 Z=+0.63 p=0.3636
  - Preview: `XNGUE TTMJEWFX MATH DS ABG JCHTDIEGM RPBT RSC EAHOI UEO OP BOHLAT NGEE PSBEAEA LEO EOHCN ORS ANGWIAN`
- `stream4:nodigraph:LP2_S05_MOBIUS`: evals=`2,386,111`, t=`0.2s`, best=`-6.4019` (4g=`-6.405`, wh=`0.03`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=LANGWRPRNIATHHGAEWTH`) | nulls=10 mean=-6.308 Z=-1.09 p=0.8182
  - Preview: `IAINDTONGIFLESJ LPNOSRMP L HAXWP DFLIE SW MRD HJG DLGIFS ELDGO EPIDAP OBP ECH HEOS RGE FFRODEO NU OA`
- `stream4:nodigraph:LP2_S02_SPIRALS`: evals=`2,386,086`, t=`0.2s`, best=`-6.1270` (4g=`-6.128`, wh=`0.01`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=WJXEAEOYMAEMLIAINGOEIIA`) | nulls=10 mean=-6.352 Z=+1.87 p=0.0909
  - Preview: `PN TYUTWEMAWBTH SRD STGO HSAESTEM BURTHIRB UYCUUHH MOEL FREIAFD GROHOFJUUEFX G CNENROEXWC EL YSEI PO`
- `stream4:nodigraph:LP2_S08_CUNEIFORM`: evals=`2,385,476`, t=`0.2s`, best=`-6.3144` (4g=`-6.319`, wh=`0.03`, `diff1_pt_mcmc`: `P=13 adv=0 ir=-1 op=0 key=JRNGEAESEDSXIMEO`) | nulls=10 mean=-6.355 Z=+0.36 p=0.3636
  - Preview: `HD FF SAE AEBSC HLE REL TYAXRN SDOJS DCAEB OH DAPOGYO ACXASEOYPO EGYUXU WESTHIS MRE PATH NGLNG ET UG`
- `stream4:nodigraph:LP2_S04_MOBIUS_SQ`: evals=`2,386,383`, t=`0.1s`, best=`-5.5753` (4g=`-5.577`, wh=`0.03`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=NGNGEIASLMTHWTHTHTHUTHWNG`) | nulls=10 mean=-5.448 Z=-1.13 p=0.9091
  - Preview: `HNUU MPHDA DHET DE AFSAD OFME XUPTA OIATGNEO XTUXB UMJTHCE ODE RTC EXULDAEWSC ITSOUGH JHO PAEOEBB ER`
- `stream4:nodigraph:LP2_S07_WING_TREE`: evals=`2,386,915`, t=`0.2s`, best=`-6.3082` (4g=`-6.308`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=BHYUGJTHRYNODBDEOS`) | nulls=10 mean=-6.339 Z=+0.24 p=0.3636
  - Preview: `THST OEEGMYSOAFISE XWJJ AOETOEOEPP PE GDW UPP EO W USX CGIAL AAHWNGIJ EOT GHDRYNATHI GWCL PO GGP CAS`
- `stream4:nodigraph:LP2_S11_DEAD_TREE`: evals=`2,384,456`, t=`0.2s`, best=`-6.0108` (4g=`-6.011`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=WTACHWGROEHGBNGCJ`) | nulls=10 mean=-6.323 Z=+3.06 p=0.0909 **[FLAGGED FOR PHASE 3!]**
  - Preview: `G FA YAILNJTD GJYRBRY SUI WOSAEEA R YSIA OTS OMST HINST AJU LL Y IXRFUNL OTH TOLO RGEMENG OXU PS MDA`
- `stream4:nodigraph:LP2_S06_MAYFLY`: evals=`2,387,131`, t=`0.2s`, best=`-6.4790` (4g=`-6.484`, wh=`0.03`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=FFHRDGEACJGWEHT`) | nulls=10 mean=-6.343 Z=-1.97 p=1.0000
  - Preview: `UD RILTHIW OEUS PAEXOET DOSREEUO GIOE HUTH BEAWYGW EHCAA BADDW EFRGNYT UNGTSFE AEICTH YFMD LTYU THOU`
- `stream4:nodigraph:LP2_S01_CROSSES`: evals=`2,384,018`, t=`0.2s`, best=`-6.2931` (4g=`-6.293`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=AXRHTHBIAWFSXOONGTHN`) | nulls=10 mean=-6.333 Z=+0.53 p=0.3636
  - Preview: `LHGGUAEIA SAEWFI CWSA MWO HEA FNOAERBSBETA RHHTD EANGR EOUF UMAE HOEYS SHEO CDBJETH PEHEANNEBYSP PY `
- `stream4:nodigraph:LP2_S10_RSA_RUNES`: evals=`2,385,881`, t=`0.1s`, best=`-5.2154` (4g=`-5.215`, wh=`0.00`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=JLROOSNXCIJLWSDNG`) | nulls=10 mean=-5.408 Z=+2.31 p=0.0909
  - Preview: `T FE SBT HI FUOC IITEWP TB RANH WBU DOPNG SHULFC OSG HIL DIIAP BAIAMEE JREEX LJ ERUEOLM NYO UEHEOEI `
- `stream4:nodigraph:PAGE_P15_LP2_00`: evals=`2,385,216`, t=`0.2s`, best=`-5.9985` (4g=`-6.000`, wh=`0.02`, `diff1_pt_mcmc`: `P=16 adv=0 ir=-1 op=0 key=THROHXEACURHXOOWED`) | nulls=10 mean=-6.099 Z=+0.93 p=0.1818
  - Preview: `PEWGEXOU JOWFI MLUB FHO AEWB GCIAERBFURNC CHAECT CCPR EOUX XCE EDYO RUE UUBJET YRUNINGGMNGN LY GI IA`
- `stream4:nodigraph:PAGE_P70_LP2_55`: evals=`2,386,721`, t=`0.1s`, best=`-3.4295` (4g=`-3.434`, wh=`0.06`, `diff1_pt_mcmc`: `P=14 adv=0 ir=-1 op=0 key=LBOMWONGOBWOESLOE`) | nulls=10 mean=-3.853 Z=+1.82 p=0.1818
  - Preview: `U TLUM CI DB ERHYSO TAWSXR ON GESDOEDUEBIWE MESEAD YOUO FO ETRESGE IGNTIND AB ATEDAT EFT YDE`

### Stream 5 — Anomaly-Driven Deep Follow-Up & Phase-3 Verification (`n_nulls = 50`)
- **Stream 5A-1 (IoC Universal Layer-Peel across 58 running-key corpora / 22.96M runes):** `412,692,210` evals in `13.1s`; ZERO hits exceeded `IoC > 0.0435` (vs `~0.061` for Monoalphabetic/Transposed/Non-English prose).
- **Stream 5A-2 (IoC Layer-Peel across Math/KW/707k LFSR-2):** `4,265,331` evals; max single-trial `IoC = 0.03808` (`LP2_S11_DEAD_TREE`, kw `MACEDONIA`) FAILED zero-refit cross-half transfer (`heldout 250 runes IoC = 0.03489, Z = +0.40`).
- **Stream 5A-3 (All-Pairs Inter-Page Self-Keying, 55×73 pages):** `249,920` evals; max `IoC = 0.04092` (Bonferroni noise).
- **Stream 5B (Unconstrained Drift-DP for Doublet-Rejection Key-Skips & Multi-Interrupts):** `1,334,944` evals; best `wh = 0.14` (noise).
- **Stream 5C (Forensic High-Period PT-MCMC P=110..150 & Progressive-Key Vigenère):** `2,022,162` evals; best `wh = 0.07` (noise).
- **Stream 5D (Base-60 keystream + Non-English Gutenberg LA/DE/FR/IT/ES RK IoC):** `300,000` evals; Base-60 best `Z = +5.13`, Non-English best `Z = +0.00` (noise).
- **Phase-3 `n_nulls = 50` (`stream2_flagged_wing_tree_nodig`):** `comb = -7.1130` vs `null_mean = -7.2801 ± 0.0811` (null_max `-7.1111`), `Z = +2.06`, `p = 0.0392`, `wh = 0.01` -> **REJECTED** (Gate 1 English=False, Gate 2 n50=False).
- **Phase-3 `n_nulls = 50` (`stream4_flagged_dead_tree_nodig`):** `comb = -6.0108` vs `null_mean = -6.3205 ± 0.1046` (null_max `-6.1178`), `Z = +2.96`, `p = 0.0196`, `wh = 0.00` -> **REJECTED** (Gate 1 English=False, Gate 2 n50=False).
- **Phase-3 `n_nulls = 50` (`stream3_topZ_mobius_sq_cicada`):** `comb = -2.6467` vs `null_mean = -2.7208 ± 0.0623` (null_max `-2.6016`), `Z = +1.19`, `p = 0.1373`, `wh = 0.11` -> **REJECTED** (Gate 1 English=False, Gate 2 n50=False).
