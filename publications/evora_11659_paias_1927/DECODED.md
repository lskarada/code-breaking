# Decipherment of Catalogue #11659 — Civil Governor of Évora to the Minister of the Interior (12 August 1927)

## Document & Physical Audit
- **Archive:** Museu da Presidência da República (Lisbon), Arquivo Óscar Carmona, `PT/MPR/AOC/CX081/007` (Record `98876`).
- **Primary scans inspected (2/2 pages):**
  - Recto (`mpr_apoc_cx081_doc007_001.tif`, `2048×1840` JPEG, SHA-256 `36cab51e3a5221b5384e81b4feb6d259b1daf53f7e39b50a4b045a730096a542`): Hughes printed telegraph tape pasted in 10 strips; header `---- s l evora 64,-126,-12,-17/25,-`; Lisbon stamp `EST. C. DOS TEL. DE LISBOA / 12 AGO 27 / 1ª SECÇÃO`; handwritten pencil ticks above code groups.
  - Verso (`mpr_apoc_cx081_doc007_002.tif`, `2048×1819` JPEG, SHA-256 `31face87f99410742f122e08fa5d56caa88ec1d4ce91d0ac88f6257670b40b50`): `Telegrama n.º 844`, address tape `= exmo ministro interior Lsboa`, shelfmark `APOC/Cx081/Doc007`.
- **Word count audit:** `4` address words (`exmo ministro interior Lsboa`) + `122` body/signature words = **`126` words** — matching the Hughes header `126` exactly.

## Recovered Codebook & Folded Pagination Rule
- **Codebook:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, Typographia do Instituto Geographico Portuguez, 1890; NYPL copy on Google Books `zNuWr_gIfCoC`, local PDF SHA-256 `6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af`).
- **Digit permutation & folded pagination law** (for 5-digit group `d1 d2 d3 d4 d5`):
  - `label = int(d2 + d3 + d4)` (3-digit custom page label, spanning `288..525` for all 238 pages of the book)
  - `line = int(d5 + d1)` (2-digit row `00..99`)
  - **First half (pages `1..118`, ascending):** if `label <= 405`, then `printed_page = label - 287` (`288..405`)
  - **Second half (pages `119..238`, descending):** if `label >= 406`, then `printed_page = 644 - label` (`525..406`)
- **Coverage:** **69 of 70 code groups (`98.6%`)** decode verbatim as printed on the Hughes tape to grammatical Portuguese; the sole exception is `23348` (`p. 47, line 82 = Cincoenta e cinco`), a clear 1-digit transmission/encipherment slip for **`24348`** (`label 434 -> 644 - 434 = p. 210, line 82 = Vida`), fitting *"attentado contra [a vida do] Excellentissimo Presidente da Republica"*.

## Raw Deterministic Key Output (`repro.py`)
```text
,= ⟦Fui⟧ ⟦Informado⟧ pelo ⟦Excellentissimo⟧ ⟦Commandante⟧ ⟦Região⟧ ter ⟦Esta⟧ ⟦Madrugada⟧ ⟦Tenente⟧ ⟦Moraes⟧ ⟦Sarmento⟧
⟦Attentado⟧ ⟦Contra⟧ ⟦Cincoenta e cinco⟧ ⟦Excellentissimo⟧ ⟦Presidente da republica⟧ tendo ⟦Disparado⟧ ⟦Dois⟧ ⟦Tiro⟧ s que por ⟦Felicidade⟧
nao ⟦Ferir. Ferimento⟧ am ⟦Sua excellencia⟧ ponto ⟦Apesar de⟧ ⟦Esta⟧ ⟦Noticia⟧ ser por ⟦Emquanto⟧ apenas ⟦Conhecido⟧
a muito ⟦Reduzido⟧ ⟦Numero⟧ ⟦Official⟧ es ⟦Guarnição⟧ e ⟦Grande⟧ ⟦Revoltar. Revolta⟧ ⟦Espirito⟧ s por ⟦Nada⟧
⟦Justificar⟧ tao ⟦Repugnante⟧ ⟦Attentado⟧ ponto rogo v excia ⟦Favòr⟧ ⟦Apresentar. Apresentação⟧ ⟦Excellentissimo⟧ ⟦Presidente da republica⟧ minhas
⟦Sincero⟧ as ⟦Felicitação⟧ oes por ⟦Sahir⟧ ⟦Illeso⟧ ⟦Attentado⟧ ⟦Revoltante⟧ e ⟦Injustificavel⟧ ponto ⟦Agradeço muito⟧ ⟦Penhorado⟧
qualquer ⟦Esclarecimento⟧ que v excia ⟦Entendo⟧ a ⟦Poder⟧ ⟦Dar⟧ me para ⟦Tranquillidade⟧ ⟦População⟧
esta ⟦Cidade⟧ virgula ⟦Sincero⟧ a ⟦Admiradôr⟧ a ⟦Excepcional⟧ es ⟦Qualidade⟧ s ⟦Sua excellencia⟧ ⟦Presidente da republica⟧ virgula
pois ⟦Após⟧ ⟦Chegada⟧ ⟦Comboio⟧ ⟦Tarde⟧ ⟦Espalhar⟧ am se ⟦Boato⟧ ⟦Terrorista⟧ s ponto governador
civil ,= joze paias
```

## Portuguese Reading
> *(Endereço no verso:)* Ex.mo Ministro do Interior, Lisboa.
>
> Fui informado pelo Excelentíssimo Comandante [da] Região ter esta madrugada [o] Tenente Morais Sarmento atentado contra [a vida (*23348* por *24348*) do] Excelentíssimo Presidente da República, tendo disparado dois tiros que por felicidade não feriram Sua Excelência. Apesar de esta notícia ser por enquanto apenas conhecida a muito reduzido número [de] oficiais [da] guarnição, é grande [a] revolta [dos] espíritos por nada justificar tão repugnante atentado. Rogo [a] V. Ex.ª [o] favor [de] apresentar [ao] Excelentíssimo Presidente da República [as] minhas sinceras felicitações por sair ileso [de] atentado revoltante e injustificável. Agradeço muito penhorado qualquer esclarecimento que V. Ex.ª entenda poder dar-me para tranquilidade [da] população [d]esta cidade, sincera admiradora [das] excepcionais qualidades [de] Sua Excelência [o] Presidente da República, pois após [a] chegada [do] comboio [da] tarde espalharam-se boatos terroristas.
>
> Governador Civil, José Paias.

## English Translation
> *(Address on verso:)* To His Excellency the Minister of the Interior, Lisbon.
>
> I have been informed by the Most Excellent Regional Commander that early this morning Lieutenant Morais Sarmento made an attempt against [the life (*23348* for *24348*) of] His Excellency the President of the Republic, having fired two shots which fortunately did not wound His Excellency. Although this news is for the time being known only to a very small number of officers of the garrison, indignation of spirits is great since nothing justifies so repugnant an attack. I beg Your Excellency to be so kind as to present to His Excellency the President of the Republic my sincere congratulations on escaping unharmed from a revolting and unjustifiable attack. I shall be deeply grateful for any clarification Your Excellency may see fit to give me to reassure the population of this city, a sincere admirer of the exceptional qualities of His Excellency the President of the Republic, since after the arrival of the afternoon train alarmist ("terrorist") rumors spread.
>
> Civil Governor, José Paias.

## Historical Context
- **Date & Event:** Sent from Évora at `17:25` on **12 August 1927** — the day of the right-wing ***Golpe dos Fifis*** (led by Filomeno da Câmara and Fidelino de Figueiredo) against General Óscar Carmona's *Ditadura Militar* cabinet. Lieutenant **Alfredo de Morais Sarmento** (*Tenente Moraes Sarmento*), who had commanded Cavalry 8 / Porto's Special Information Police earlier in 1927, confronted the government with a pistol during the coup attempt (he was subsequently deported to Angola, where he was killed in March 1930).
- **Correspondents:** **José Correia Durão Paias** (Civil Governor of Évora, `7 April 1927 – 20 October 1930`) to **Adriano da Costa Macedo** (Minister of the Interior).
- **Editorial Note on `63445 a` & `e 83993`:** In *"apenas conhecido a muito reduzido numero"*, the single clear `a` functions both as the feminine ending (*conhecida*) and/or the preposition *a*; in *"guarnição e grande revolta"*, clear `e` stands for the verb *é* ("is", printed without acute accent on Hughes telegraph tape, matching `nao`, `tao`, `excia`, `virgula`).
