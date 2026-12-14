# Samples of the generated data

Train, first 12 of each task; then 6 of the dev set (held-out wordings).

## Facts, train

**The request was sent by e-mail. Julia is under 16 years old. Gaelle is a doctor at the local hospital. She asks to read Julia's health record (rec69). Julia has collapsed and is in a medical emergency. Gaelle is not the mother of Julia. Gaelle is not treating Julia.**

```
under16(julia)
doctor(gaelle)
health(rec69)
about(rec69,julia)
emergency(julia)
-parent(gaelle,julia)
-treats(gaelle,julia)
```

**Flora would like to look at the health record (rec13) about Louis. It is not known whether Louis is in a medical emergency. Flora is not a doctor. The request arrived on Monday morning. Flora is the mother of Louis. Louis is 35 years of age.**

```
health(rec13)
about(rec13,louis)
-doctor(flora)
parent(flora,louis)
-under16(louis)
```

**Raphael has given explicit consent to the use of his data in research. Gaspard's project has no ethics approval. The file has not been pseudonymised. Gaspard works as a researcher. He wants to open the research file (rec06) that concerns Raphael.**

```
explicitconsent(raphael)
-approved(gaspard)
-pseudonymised(rec06)
researcher(gaspard)
research(rec06)
about(rec06,raphael)
```

**Chloe does not work as a doctor. The request arrived on Monday morning. Dylan is under 16 years old. Chloe is Dylan's mother. She requests the health record (rec46) of Dylan.**

```
-doctor(chloe)
under16(dylan)
parent(chloe,dylan)
health(rec46)
about(rec46,dylan)
```

**Nothing is said about how old Priya is. Eva does not treat Priya. Priya's condition is stable: there is no medical emergency. Eva is a doctor. She is not a parent of Priya. Eva asks to read Priya's health record (rec37).**

```
-treats(eva,priya)
-emergency(priya)
doctor(eva)
-parent(eva,priya)
health(rec37)
about(rec37,priya)
```

**Kevin lives in Paris. Kevin is 8 years old. Kevin does not work as a doctor. Kevin wants to check his own health record (rec10).**

```
under16(kevin)
-doctor(kevin)
health(rec10)
about(rec10,kevin)
```

**It is not known whether Chloe has consented to marketing. Kamel works in the marketing team. Kamel wants Chloe's contact details (rec27).**

```
marketing(kamel)
contact(rec27)
about(rec27,chloe)
```

**It is not known whether Flora is Mia's parent. Nothing is said about how old Mia is. It is not known whether Mia is in a medical emergency. Flora works as a doctor. Flora is not treating Mia. Flora would like to look at the health record (rec52) about Mia.**

```
doctor(flora)
-treats(flora,mia)
health(rec52)
about(rec52,mia)
```

**Dora's project has no ethics approval. She is not a researcher. Dora wants to open the research file (rec82) that concerns Theo. Theo has not given explicit consent to research use. The file is pseudonymised.**

```
-approved(dora)
-researcher(dora)
research(rec82)
about(rec82,theo)
-explicitconsent(theo)
pseudonymised(rec82)
```

**Nora's condition is stable: there is no medical emergency. Nora's age is not known. Nora has worked here for six years. Nora wants to check her own health record (rec96).**

```
-emergency(nora)
health(rec96)
about(rec96,nora)
```

**The file has been pseudonymised. Rita has given explicit consent to research use. Igor is a researcher and his project has ethics approval. He requests a research file (rec69) about Rita.**

```
pseudonymised(rec69)
explicitconsent(rita)
researcher(igor)
approved(igor)
research(rec69)
about(rec69,rita)
```

**Selma is a member of the marketing staff. Fanny never agreed to marketing. Selma wants to open the contact details (rec99) of Fanny.**

```
marketing(selma)
-consented(fanny)
contact(rec99)
about(rec99,fanny)
```

## Rules, train

**Nobody may access a person's contact details except: a marketing employee, if that person has not consented to marketing.**

```
all x all r all p (contact(r) & about(r,p) & mayaccess(x,r) -> (marketing(x) & -consented(p)))
```

**No parent may access the health record of their child if the child is 16 years old or older.**

```
all x all r all p (parent(x,p) & health(r) & about(r,p) & -under16(p) -> -mayaccess(x,r))
```

**A marketing employee may not access the contact details of another person unless that person has not consented to marketing or that person has not withdrawn their consent to marketing.**

```
all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & mayaccess(x,r) -> -consented(p) | -withdrawn(p))
```

**Parents may not access the health record of their child if the child is 16 years old or older.**

```
all x all r all p (parent(x,p) & health(r) & about(r,p) & -under16(p) -> -mayaccess(x,r))
```

**A researcher may access a research file about a person, as long as that person has given explicit consent to research use and the file is not pseudonymised.**

```
all x all r all p (researcher(x) & research(r) & about(r,p) & explicitconsent(p) & -pseudonymised(r) -> mayaccess(x,r))
```

**A researcher whose project has ethics approval may access a research file about a person if the file is not pseudonymised.**

```
all x all r all p (researcher(x) & approved(x) & research(r) & about(r,p) & -pseudonymised(r) -> mayaccess(x,r))
```

**A researcher whose project has ethics approval is allowed to access a research file about a person when the file is not pseudonymised.**

```
all x all r all p (researcher(x) & approved(x) & research(r) & about(r,p) & -pseudonymised(r) -> mayaccess(x,r))
```

**No one may access a person's contact details, except: that person; a marketing employee, if that person has not consented to marketing or that person has not withdrawn their consent to marketing; or a marketing employee, if that person has not consented to marketing.**

```
all x all r all p (contact(r) & about(r,p) & mayaccess(x,r) -> x = p | (marketing(x) & (-consented(p) | -withdrawn(p))) | (marketing(x) & -consented(p)))
```

**A researcher is allowed to access a research file about a person when that person has not given explicit consent to research use.**

```
all x all r all p (researcher(x) & research(r) & about(r,p) & -explicitconsent(p) -> mayaccess(x,r))
```

**Anyone may access any research file that is about them.**

```
all x all r (research(r) & about(r,x) -> mayaccess(x,r))
```

**A researcher may access a research file about a person, as long as that person has not given explicit consent to research use and the file is pseudonymised.**

```
all x all r all p (researcher(x) & research(r) & about(r,p) & -explicitconsent(p) & pseudonymised(r) -> mayaccess(x,r))
```

**A marketing employee is allowed to access the contact details of another person only if that person has not consented to marketing.**

```
all x all r all p (marketing(x) & contact(r) & about(r,p) & x != p & mayaccess(x,r) -> -consented(p))
```

## Facts, dev

**It is not clear whether Amel is treating Helena. Helena is a 13-year-old child. She is having a medical emergency. Amel tries to view Helena's health record (rec02).**

```
under16(helena)
emergency(helena)
health(rec02)
about(rec02,helena)
```

**Samuel holds ethics approval for his project. The data in the file are not pseudonymised. Bastien did not explicitly consent to research use. Samuel is not part of any research team. He would like access to a research file (rec49) about Bastien.**

```
approved(samuel)
-pseudonymised(rec49)
-explicitconsent(bastien)
-researcher(samuel)
research(rec49)
about(rec49,bastien)
```

**Etienne requests access to his own health record (rec51). Etienne is not a physician. There is no medical emergency for Etienne. Etienne is a 19-year-old adult.**

```
health(rec51)
about(rec51,etienne)
-doctor(etienne)
-emergency(etienne)
-under16(etienne)
```

**Beatrice has not opted out of marketing. Rayan requests the contact details (rec28) of Beatrice. Beatrice opted in to marketing. Rayan is employed in marketing.**

```
-withdrawn(beatrice)
contact(rec28)
about(rec28,beatrice)
consented(beatrice)
marketing(rayan)
```

**Odile tries to view Ivan's health record (rec32). There is no medical emergency for Ivan. Odile is not a physician. Odile works at the Lyon office. Ivan is the son of Odile. Ivan is an 18-year-old adult. Ivan is not a patient of Odile.**

```
health(rec32)
about(rec32,ivan)
-emergency(ivan)
-doctor(odile)
parent(odile,ivan)
-under16(ivan)
-treats(odile,ivan)
```

**Raphael is a 3-year-old child. Gabriel is not a physician. Raphael is the son of Gabriel. Gabriel works at the Lyon office. Gabriel tries to view Raphael's health record (rec08).**

```
under16(raphael)
-doctor(gabriel)
parent(gabriel,raphael)
health(rec08)
about(rec08,raphael)
```

## Rules, dev

**Only the following may access a person's contact details: that person; or a marketing employee, if that person has not withdrawn their consent to marketing.**

```
all x all r all p (contact(r) & about(r,p) & mayaccess(x,r) -> x = p | (marketing(x) & -withdrawn(p)))
```

**It is forbidden for a researcher whose project has ethics approval to access a research file about another person who has not given explicit consent to research use.**

```
all x all r all p (researcher(x) & approved(x) & research(r) & about(r,p) & x != p & -explicitconsent(p) -> -mayaccess(x,r))
```

**A doctor must not access the health record of another person unless that person is in a medical emergency.**

```
all x all r all p (doctor(x) & health(r) & about(r,p) & x != p & mayaccess(x,r) -> emergency(p))
```

**A researcher whose project has ethics approval must not access a research file about another person unless the file is pseudonymised.**

```
all x all r all p (researcher(x) & approved(x) & research(r) & about(r,p) & x != p & mayaccess(x,r) -> pseudonymised(r))
```

**A researcher is allowed to access all pseudonymised research files.**

```
all x all r (researcher(x) & research(r) & pseudonymised(r) -> mayaccess(x,r))
```

**Only the following may access a person's contact details: that person; a marketing employee, if that person has consented to marketing; or a marketing employee, if that person has consented to marketing or that person has withdrawn their consent to marketing.**

```
all x all r all p (contact(r) & about(r,p) & mayaccess(x,r) -> x = p | (marketing(x) & consented(p)) | (marketing(x) & (consented(p) | withdrawn(p))))
```

