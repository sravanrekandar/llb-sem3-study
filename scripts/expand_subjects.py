"""Rebuild four subject JSON files. Administrative data is untouched."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SC='Supreme Court of India'; UK='United Kingdom (historical common-law authority)'; PC='Privy Council'
class Subject:
 def __init__(self,id,note): self.d=dict(id=id,status='ready',topics=[],cases=[],sections=[],problems=[],note=note)
 def sections(self,act,lines):
  for l in lines.strip().splitlines():
   i,n,t,s=l.split('|'); self.d['sections'].append(dict(id=i,act=act,section=n,title=t,summary=s,sourceQuery=f'{act} {n} bare act'))
 def cases(self,lines):
  for l in lines.strip().splitlines():
   i,t,y,ct,secs,f,j,r=l.split('|'); ss=secs.split(',') if secs else []; names={s['id']:s['act']+' '+s['section'] for s in self.d['sections']}; self.d['cases'].append(dict(id=i,title=t,year=int(y),court={'SC':SC,'UK':UK,'PC':PC}.get(ct,ct),facts=f,foundation='Revision foundation: '+('; '.join(names[s] for s in ss) if ss else 'Common-law interpretive or equitable principle.'),judgment=j,ratio=r,relevance='See linked topics for exam application.',otherDescription='Concise study paraphrase. Historical authorities illustrate the doctrine; linked provisions may be modern analogues rather than provisions construed in the judgment.',verification='Supplementary exam note; full judgment not individually verified.',sourceQuery=f'{t} {y} judgment',relatedSections=ss,foundationSections=ss))
 def topics(self,lines):
  for l in lines.strip().splitlines():
   i,t,p,parts,s,secs,core,extra=l.split('|'); self.d['topics'].append(dict(id=i,title=t,priority={'M':'must','I':'important','B':'backup'}[p],summary=s,sections=secs.split(',') if secs else [],coreCases=core.split(',') if core else [],additionalCases=extra.split(',') if extra else [],parts=list(parts)))
 def problems(self,lines):
  for l in lines.strip().splitlines():
   i,t,f,tp,sec,c,a=l.split('|'); self.d['problems'].append(dict(id=i,title=t,facts=f,topic=tp,section=sec,case=c,analysis=a))
 def save(self):
  for c in self.d['cases']:
   c['relevance']='; '.join(t['title'] for t in self.d['topics'] if c['id'] in t['coreCases']+t['additionalCases']) or 'Related doctrinal reading.'
  (ROOT/'data/subjects'/f"{self.d['id']}.json").write_text(json.dumps(self.d,ensure_ascii=False,indent=2)+'\n')
p=Subject('property','AU syllabus p. 46; assignments p. 1; mid-sems pp. 1–2. Priority is study guidance. Cases and statute summaries supplement the university questions; historical cases may predate amendments.')
p.sections('Transfer of Property Act, 1882','''
s3|Section 3|Interpretation and notice|Defines immovable property inclusions/exclusions, attestation and notice including constructive notice.
s5|Section 5|Transfer of property|Act conveying property by a living person to one or more living persons or self and others.
s6|Section 6|Transferability|Property may be transferred except statutory exclusions including mere expectancy and mere right to sue.
s7|Section 7|Competence|Transferor must be competent to contract and entitled or authorised to dispose of transferable property.
s8|Section 8|Operation of transfer|Unless contrary intention, transfer passes the interest and its legal incidents.
s9|Section 9|Oral transfer|Transfer may be oral unless writing expressly required by law.
s10|Section 10|Restraint on alienation|Absolute restraint generally void, subject to statutory exceptions.
s11|Section 11|Restraint on enjoyment|Direction inconsistent with absolute interest generally ineffective, subject to statutory exception.
s13|Section 13|Unborn beneficiary|Prior interest and whole remaining interest required for an unborn beneficiary.
s14|Section 14|Perpetuity|Vesting cannot be postponed beyond lives in being and minority of the ultimate beneficiary as prescribed.
s19|Section 19|Vested interest|Interest vests unless contrary intention appears, even if enjoyment postponed.
s21|Section 21|Contingent interest|Interest depends on uncertain event occurring or not occurring.
s25|Section 25|Invalid conditions|Impossible, unlawful, fraudulent, injurious or immoral conditions invalidate dependent interests.
s35|Section 35|Election|Person accepting a benefit under a transaction must elect when it purports to transfer that person's property without authority.
s40|Section 40|Obligations annexed to ownership|Certain obligations enforceable against gratuitous transferees or transferees with notice.
s41|Section 41|Ostensible owner|Consent of real owner, consideration, reasonable inquiry and good faith protect transferee.
s43|Section 43|Feeding the grant by estoppel|Transferor falsely or erroneously representing authority later acquires interest; transferee may elect while contract subsists, subject to protected third parties.
s52|Section 52|Lis pendens|During non-collusive litigation directly concerning immovable property, transfers cannot prejudice rights under decree except with court authority.
s53|Section 53|Fraudulent transfer|Transfer intended to defeat or delay creditors is voidable at their option, subject to protection for good-faith transferees for consideration.
s53a|Section 53A|Part performance|Written signed contract, possession in part performance and readiness/willingness may protect possession; post-2001 registration required for this purpose.
s54|Section 54|Sale|Transfer of ownership for price; agreement to sell alone creates no interest or charge.
s55|Section 55|Buyer and seller rights and liabilities|Disclosure, title documents, payment, possession and other reciprocal duties unless contract provides otherwise.
s58|Section 58|Mortgage and kinds|Transfer of interest in specific immovable property to secure money or pecuniary liability; six statutory kinds.
s59|Section 59|Mortgage formalities|Registered signed attested instrument generally required for principal of Rs 100 or more, except mortgage by deposit of title deeds.
s60|Section 60|Redemption|Mortgagor can redeem on payment or tender after principal becomes due until extinguished by act of parties or decree.
s67|Section 67|Foreclosure or sale|Mortgagee remedies depend on kind of mortgage and statutory exceptions.
s68|Section 68|Suit for mortgage money|Personal recovery only in specified cases.
s76|Section 76|Mortgagee in possession|Manage prudently, collect rents and account; other statutory duties.
s81|Section 81|Marshalling|Subsequent mortgagee can require prior mortgagee to resort to other properties if possible without prejudice.
s82|Section 82|Contribution|Properties subject to common mortgage contribute proportionately subject to statutory rules.
s92|Section 92|Subrogation|Qualified redeeming person succeeds to redeemed mortgagee rights; conventional subrogation requires registered agreement.
s100|Section 100|Charge|Property made security for payment without creating mortgage interest.
s105|Section 105|Lease|Transfer of right to enjoy immovable property for time or in perpetuity for consideration.
s106|Section 106|Duration and notice|Default leases and notice periods subject to contract, local law or usage.
s107|Section 107|Lease formalities|Year-to-year, term exceeding one year or yearly rent requires registered instrument.
s108|Section 108|Lessor and lessee duties|Reciprocal rights and liabilities unless agreement or local usage differs.
s111|Section 111|Determination of lease|Expiry, event, merger, surrender, forfeiture and notice among modes.
s116|Section 116|Holding over|Continued possession with lessor assent creates renewed periodic tenancy, subject to agreement.
s118|Section 118|Exchange|Mutual transfer of ownership of one thing for another, not solely money on both sides.
s122|Section 122|Gift|Voluntary transfer of existing property without consideration, accepted during donor lifetime while capable.
s123|Section 123|Gift formalities|Immovable gift requires registered instrument signed by donor and attested by two witnesses.
s126|Section 126|Revocation of gift|Suspension or revocation allowed only on recognised statutory grounds.
s127|Section 127|Onerous gift|Single transfer of several things with burden requires acceptance of the whole or none, subject to statutory rules.
s128|Section 128|Universal donee|Donee of whole property liable for donor debts to extent of property received.
s129|Section 129|Savings for gifts|Saves gifts of movable property in contemplation of death and rules of Muhammadan law.
s130|Section 130|Actionable claim assignment|Transfer by written instrument signed by transferor or authorised agent.''')
p.sections('Indian Easements Act, 1882','''
e4|Section 4|Easement|Right of dominant owner or occupier over another land for beneficial enjoyment of dominant land.
e5|Section 5|Kinds|Continuous/discontinuous and apparent/non-apparent easements.
e13|Section 13|Necessity and quasi-easements|Implied rights on severance in specified circumstances.
e15|Section 15|Prescription|Peaceable, open, as-of-right enjoyment without interruption for statutory period, generally 20 years or 30 against government.
e37|Sections 37–48|Extinction|Extinction by release, expiry, necessity ceasing, unity of ownership, non-enjoyment and other specified grounds.
e52|Section 52|Licence|Permission to do something on another's immovable property without creating an easement or interest.
e60|Section 60|Revocability|Licence generally revocable except statutory circumstances such as permanent work with expenditure acting on licence.''')
p.sections('Registration Act, 1908','''
r17|Section 17(1A)|Registration of part-performance contracts|Post-2001 contracts relied on for Section 53A must be registered.''')
p.cases('''
anand|Anand Behera v. State of Orissa|1955|SC|s3|Rights to catch and carry away fish from a lake were granted orally.|The claimed right was treated as a benefit arising out of land requiring registration.|Profit a prendre may constitute immovable property.
shantabai|Shantabai v. State of Bombay|1958|SC|s3|A document granted rights to enter forest land and cut trees over an extended term.|The Court distinguished standing timber from rights in growing trees and considered registration.|Nature and duration of rights determine whether they are immovable property.
jumma|Jumma Masjid, Mercara v. Kodimaniandra Deviah|1962|SC|s6,s43|Transferors purported to sell property as owners before acquiring an interest by succession.|The Court allowed Section 43 to operate if the statutory requirements were met.|Section 43 can feed a later-acquired interest despite Section 6(a), where transfer was of represented ownership.
 tagore|Tagore v. Tagore|1872|PC|s13,s14|A Hindu testator attempted to create successive estates unknown to Hindu law.|The novel estates were not recognised.|Transfers to unborn persons and successive estates must conform to legally permitted interests.
sopher|Sopher v. Administrator-General of Bengal|1944|PC|s13,s14|A testamentary disposition created successive interests for unborn beneficiaries.|The disposition was tested against the rule requiring the entire remaining interest.|An unborn beneficiary must receive the whole remaining interest under the analogous testamentary rule.
rajes|Rajes Kanta Roy v. Santi Debi|1957|SC|s19,s21|A trust deed postponed enjoyment of interests until debts were discharged.|The Court construed the instrument as creating vested interests.|Postponement of enjoyment alone does not make an interest contingent.
codrington|Codrington v. Codrington|1875|UK|s35|A beneficiary asserted rights inconsistent with a testamentary disposition conferring benefits.|The equitable obligation to elect was recognised.|A beneficiary cannot both accept a benefit and defeat the same instrument's inconsistent disposition.
cbeep|C. Beepathuma v. Velasari Shankaranarayana Kadambolithaya|1965|SC|s35|Parties sought to accept benefits while disputing obligations under a transaction.|The Court applied the doctrine of election.|One who accepts a benefit under an instrument must accept its accompanying burden where election applies.
ramcoomar|Ramcoomar Koondoo v. Macqueen|1872|PC|s41|A real owner allowed another to appear as owner and a purchaser dealt with that apparent owner.|Equity protected a purchaser meeting the requisite conditions.|A real owner who permits apparent ownership may be estopped against a bona fide purchaser after inquiry.
hardev|Hardev Singh v. Gurmail Singh|2007|SC|s41,s43|A disputed transfer was challenged on the basis of the transferor's title and representations.|The Court distinguished protection under Sections 41 and 43.|Sections 41 and 43 operate on different prerequisites; establish each element separately.
bellamy|Bellamy v. Sabine|1857|UK|s52|An interest was transferred while litigation over property was pending.|The transferee was bound by the outcome of the litigation.|Lis pendens rests on necessity of effective adjudication, not actual notice.
jayaram|Jayaram Mudaliar v. Ayyaswami|1972|SC|s52|Rights in property were asserted through dealings during pending litigation.|The Court explained why litigation must bind persons claiming through parties.|A pendente lite transferee takes subject to the result of litigation.
thomson|Thomson Press (India) Ltd. v. Nanak Builders & Investors Pvt. Ltd.|2013|SC|s52|Property was purchased during a specific performance suit.|The transferee could be impleaded but remained bound by the outcome.|A pendente lite sale is not automatically void; it is subordinate to the decree.
craig|Musahar Sahu v. Hakim Lal|1915|PC|s53|A debtor preferred one creditor over others by a transfer.|The preference was not automatically treated as a fraudulent transfer.|A genuine preference is distinct from a transfer intended to defeat or delay creditors.
nathulal|Nathulal v. Phoolchand|1970|SC|s53a|A purchaser in possession sought protection while obligations under an agreement remained outstanding.|The Court examined readiness and willingness under Section 53A.|Part performance requires compliance or willingness to perform the transferee's obligations.
rambhau|Rambhau Namdeo Gajre v. Narayan Bapuji Dhotra|2004|SC|s53a,s54|Possession was claimed on the basis of part performance and subsequent dealings.|The Court held Section 53A does not convey ownership.|Part performance is a shield for possession, not a source of title.
suraj|Suraj Lamp & Industries v. State of Haryana|2012|SC|s54,r17|Property was commonly conveyed through sale agreements, powers of attorney and wills instead of conveyances.|The Court clarified that such arrangements do not convey title as sales.|A valid conveyance is required for transfer of ownership; genuine agency arrangements are distinct.
narandas|Narandas Karsondas v. S.A. Kamtam|1977|SC|s54,s60|A mortgagee arranged a sale of mortgaged property before a completed conveyance.|The Court held redemption had not been extinguished merely by the contract of sale.|Agreement to sell creates no interest; redemption survives until legally extinguished.
kaliaperumal|Kaliaperumal v. Rajagopal|2009|SC|s54,s55|A registered sale deed was executed but the purchase price was disputed.|The Court examined the parties' intention regarding passing of title.|Payment of entire price is not invariably essential to title passing; intention governs.
chunchun|Chunchun Jha v. Ebadat Ali|1954|SC|s58|A deed appeared to sell property subject to a condition of reconveyance.|The Court construed the document to distinguish sale with repurchase from mortgage.|For mortgage by conditional sale, the condition must be in the same document; intention is decisive.
ganga|Ganga Dhar v. Shankar Lal|1958|SC|s60|A mortgage included restrictive redemption terms.|The Court assessed whether the terms were a clog on redemption.|A mortgage cannot contain a term that destroys the right to redeem.
seth|Seth Ganga Dhar v. Shankar Lal|1958|SC|s60|A long redemption period was challenged.|The Court distinguished a long term from an oppressive clog.|Length alone is not necessarily a clog; examine fairness and terms.
noakes|Noakes & Co. v. Rice|1902|UK|s60|A mortgage required a continuing trade tie even after repayment.|The continuing restraint was held invalid.|A collateral advantage cannot improperly fetter redemption after the debt is discharged.
knight|Kreglinger v. New Patagonia Meat and Cold Storage Co.|1914|UK|s60|A loan was accompanied by a commercial option to purchase sheepskins.|The collateral option was upheld on its facts.|Independent collateral advantages may survive if not unfair or inconsistent with redemption.
ganeshi|Ganeshi Lal v. Joti Pershad|1953|SC|s82,s92|One co-mortgagor redeemed a common mortgage for less than the amount due and sought contribution from the others.|Applying equitable principles rather than the TPA in that jurisdiction, the Court limited recovery to the others’ proportionate shares of the amount actually paid.|Equitable subrogation secures reimbursement of actual excess payment, not a profit on redemption.
associated|Associated Hotels of India Ltd. v. R.N. Kapoor|1959|SC|s105,e52|A hotel granted use of rooms for business purposes and disputed tenancy status.|The Court set out tests distinguishing lease and licence.|Intention and creation of an interest matter; exclusive possession is relevant but not conclusive.
 delta|Delta International Ltd. v. Shyam Sundar Ganeriwalla|1999|SC|s105,e52|An occupation agreement was disputed as lease or licence.|The Court examined the agreement as a whole and parties' intention.|Labels are not decisive; determine whether an interest in property is created.
antony|Anthony v. K.C. Ittoop & Sons|2000|SC|s107|A lease deed requiring registration was unregistered, but the occupant was inducted and paid rent.|The Court recognised that a periodic tenancy could arise independently of the unregistered deed.|An ineffective long-term lease deed does not necessarily exclude a valid periodic tenancy.
bhawanji|Bhawanji Lakhamshi v. Himatlal Jamnadas Dani|1972|SC|s116|An occupant remained after a lease expired.|The Court explained the requirement of landlord assent.|Holding over requires bilateral assent, not mere continued possession.
shanti|Shanti Prasad Devi v. Shankar Mahto|2005|SC|s116|Rent was accepted after a fixed lease expired amid a renewal dispute.|The Court found mere acceptance insufficient in the circumstances to establish renewal.|Holding over depends on assent and contractual circumstances.
pramod|Pramod Kumar Jaiswal v. Bibi Husn Bano|2005|SC|s111|A tenant acquired only part of the landlord's interest.|The Court held the tenancy was not extinguished by merger.|Merger requires complete unity of the relevant interests in the same right.
renikuntla|Renikuntla Rajamma v. K. Sarwanamma|2014|SC|s122,s123|A donor executed a registered gift while reserving enjoyment for life.|The gift was upheld if accepted and otherwise valid.|Delivery of physical possession is not essential for an immovable gift; life enjoyment may be reserved.
kbal|K. Balakrishnan v. K. Kamalam|2004|SC|s122,s126|A gift was made to a minor and later disputed.|The Court recognised acceptance in the circumstances and restricted revocation.|A beneficial gift to a minor may be accepted on the minor's behalf.
hafeeza|Hafeeza Bibi v. Shaikh Farid|2011|SC|s129|A Muslim gift was disputed for want of registration.|The Court recognised the distinct requirements of Muslim law.|Declaration, acceptance and delivery of possession govern a valid hiba; a writing is not always constitutive.
vasudev|Vasudev Ramchandra Shelat v. Pranlal Jayanand Thakar|1974|SC|s122|A donor executed a gift of shares but formal transfer remained incomplete.|The Court examined completion of the gift between parties.|A donor who has done what is required to transfer a gift may create enforceable beneficial rights.
hero|Hero Vinoth v. Seshammal|2006|SC|e13,e37|A right of way was disputed as an easement of necessity or a grant.|The Court distinguished necessity from express grant.|An easement of necessity ends when necessity ceases; a grant may continue.
 bachhaj|Bachhaj Nahar v. Nilima Mandal|2008|SC|e4,e15|A court granted an easement despite inadequate pleadings on that basis.|The Court set aside relief not founded on pleadings and proof.|An easement must be specifically pleaded and proved according to its type.
justin|Justiniano Antao v. Bernadette B. Pereira|2005|SC|e15|A claimant asserted a prescriptive right of way.|The claim failed for lack of proof of statutory enjoyment.|Prescription requires clear proof of as-of-right enjoyment for the statutory period.
ram|Ram Sarup Gupta v. Bishun Narain Inter College|1987|SC|e52,e60|A school carried out permanent work on land under permission.|The Court recognised irrevocability of licence on the facts.|Permanent work and expenditure in reliance on licence may make it irrevocable.
 jugalkishore|Jugalkishore Saraf v. Raw Cotton Co. Ltd.|1955|SC|s130|An assignment of a debt was followed by a decree and enforcement dispute.|The Court considered the effect of written assignment and procedural enforcement.|Assignment of actionable claims and execution rights must be distinguished.
'''.replace('\n ','\n'))
# remove duplicate alias of same authority
p.d['cases']=[c for c in p.d['cases'] if c['id']!='seth']
p.topics('''
transfer|Transfer of property and competence|M|AB|Meaning, living persons, competence, operation and oral transfers.|s5,s7,s8,s9|suraj|anand
property-types|Kinds of property and notice|I|AB|Movable, immovable, tangible, intangible and public/private property; actual and constructive notice.|s3|anand,shantabai|
nontransfer|Property which cannot be transferred|M|ABC|Section 6 exceptions: expectancy, mere right to sue, public office and other non-transferable interests.|s6|jumma|tagore
restraint|Restraint on alienation and enjoyment|I|ABC|Absolute restraint generally void; distinguish partial and statutory exceptions.|s10,s11|tagore|
unborn|Transfer to unborn person|M|ABC|Prior interest and entire remaining interest for unborn beneficiary.|s13,s14|tagore,sopher|
perpetuity|Rule against perpetuity|M|ABC|Limits postponement of vesting; distinguish duration from vesting.|s14|sopher,tagore|
vested|Vested and contingent interests|M|ABC|Distinguish certainty of vesting from uncertain conditions and postponed enjoyment.|s19,s21|rajes|
conditions|Condition precedent and subsequent|I|ABC|Test validity of conditions and effect on creation or termination of interests.|s25,s19,s21|rajes|
election|Doctrine of election|M|ABC|Accepting benefit under an instrument while rejecting its inconsistent disposition is impermissible.|s35|cbeep,codrington|
covenants|Covenants and acquiescence|I|AC|Obligations annexed to ownership and equitable conduct; notice matters.|s40,s41|ramcoomar|
ostensible|Transfer by ostensible owner|M|ABC|Consent, consideration, reasonable care and good faith.|s41|ramcoomar,hardev|
feeding|Feeding grant by estoppel|M|ABC|Later-acquired title may feed earlier purported transfer for consideration.|s43,s6|jumma,hardev|
lis|Lis pendens|M|ABC|Transfer during pending litigation remains subject to decree.|s52|jayaram,thomson|bellamy
fraud|Fraudulent transfer|I|ABC|Creditor protection against transfers intended to defeat or delay recovery.|s53|craig|
part-performance|Doctrine of part performance|M|ABC|Possession protected under written contract and willingness; registration requirement after 2001.|s53a,r17|nathulal,rambhau|suraj
sale|Sale and agreement to sell|M|ABC|Ownership for price versus personal contractual claim.|s54|suraj,narandas,kaliaperumal|
buyer-seller|Rights and duties of buyer and seller|M|BC|Disclosure, title, price, possession, risk and statutory charges.|s55,s54|kaliaperumal,narandas|
mortgage|Mortgage: definition and six kinds|M|ABC|Simple, conditional sale, usufructuary, English, deposit of title deeds and anomalous.|s58,s59|chunchun,narandas|
conditional-sale|Mortgage by conditional sale|M|ABC|Same document and intention distinguish from sale with repurchase.|s58|chunchun|
redemption|Right of redemption and clog|M|ABC|Once a mortgage always a mortgage; right persists until lawful extinction.|s60|ganga,narandas,noakes|knight
mortgagee|Mortgagee rights and liabilities|I|AB|Foreclosure, sale, money suit and duties of mortgagee in possession.|s67,s68,s76|narandas,ganga|
marshalling|Marshalling and contribution|I|ABC|Allocate security burden without prejudice to protected parties.|s81,s82|ganeshi|
subrogation|Legal and conventional subrogation|M|ABC|Redeemer succeeds to discharged security subject to Section 92.|s92|ganeshi|
charge|Charge versus mortgage|I|AB|Security without transfer of an interest by mortgage.|s100,s58|chunchun|
lease|Lease, formalities and licence|M|ABC|Transfer of right to enjoy property, not mere permission.|s105,s106,s107,e52|associated,delta,antony|
lessor-lessee|Rights and liabilities of lessor and lessee|M|BC|Section 108 duties and rights, subject to agreement and local usage.|s108|associated,antony|
determination|Determination of lease|M|ABC|Expiry, merger, surrender, forfeiture and notice.|s111|pramod,bhawanji|
tenancies|Tenancy at will, sufferance and holding over|M|ABC|Distinguish permissive occupation and renewed tenancy with assent.|s105,s116|bhawanji,shanti,antony|
gift|Gift: essentials and acceptance|M|ABC|Voluntary existing property transfer, no consideration and acceptance.|s122,s123|renikuntla,kbal|vasudev
revocation|Conditional and revocable gifts|I|ABC|Revocation only on statutory grounds; reserved enjoyment does not itself invalidate gift.|s126,s122|kbal,renikuntla|
onerous|Onerous gift and universal donee|I|AB|Acceptance with burdens and limited liability for donor debts.|s127,s128|kbal|
mortis|Donatio mortis causa and Muslim gift|I|A|Special savings; distinguish gifts in contemplation of death and hiba.|s129|hafeeza|
exchange|Exchange|M|A|Mutual transfer of ownership, distinguished from sale.|s118,s54||
actionable|Actionable claims and assignment|M|AB|Written transfer of actionable claim, distinguish possession and secured debts.|s130,s3|jugalkishore|
easement|Easements and kinds|M|ABC|Dominant and servient heritage; beneficial enjoyment; continuous and apparent classifications.|e4,e5|hero,bachhaj|
necessity|Easement of necessity and quasi-easement|M|ABC|Implied on severance where statutory conditions met.|e13,e37|hero,bachhaj|
prescription|Easement by prescription|M|ABC|Open, peaceable, as-of-right uninterrupted enjoyment for required period.|e15|justin,bachhaj|
extinction|Termination of easement|M|ABC|Release, expiry, unity, non-enjoyment, cessation of necessity.|e37|hero|
licence|Licence versus easement|M|ABC|Licence creates permission, not property interest; some licences irrevocable.|e52,e60,e4|ram,associated,delta|
''')
p.problems('''
owner|Sale by apparent owner|A lets B appear as owner; C buys after reasonable inquiry in good faith. A challenges sale.|ostensible|s41|ramcoomar|Establish A's consent, consideration, reasonable care and good faith. If all elements are proved, Section 41 protects C.
elect|Gift of another person's property|A purports to give B's property to C and confers money on B under same instrument. B accepts money then claims property.|election|s35|cbeep|B must elect between confirming transfer and dissenting with relinquishment of benefit, subject to statutory exceptions.
conditional|Conditional sale mortgage|A borrows money and executes apparent sale with repayment condition in same deed.|conditional-sale|s58|chunchun|Same document satisfies formal condition; interpret intent to secure debt rather than outright sale. If mortgage, redemption remains available.
merger|Tenant buys ownership|A leases house to B; B acquires entire reversion in same right.|determination|s111|pramod|Complete union of lessor and lessee interests in same person and right determines lease by merger; partial acquisition may not.
vesting|Gift for unborn child|A transfers life interest to B, remainder to B's future child for life only.|unborn|s13|sopher|Unborn person must take whole remaining interest; limited life interest fails statutory rule.
litigation|Purchase during title suit|B sells disputed land to C during pending title litigation.|lis|s52|thomson|C takes subject to decree, even if unaware. Transfer is not necessarily void.
possess|Unregistered agreement and possession|Buyer holds possession under an unregistered post-2001 written sale agreement.|part-performance|r17|rambhau|Section 53A protection requires registration for such contracts; possession alone does not create ownership. Consider separate contractual remedies.
clog|Mortgage bars redemption forever|Loan deed states borrower can never redeem the land.|redemption|s60|ganga|A term destroying statutory redemption is a clog; distinguish lawful extinction by decree or parties.
way|Alternate access appears|A's easement of necessity is claimed after new access becomes available.|necessity|e37|hero|If the right truly arose from necessity, it ends when necessity ceases; express grant is different.
''')
p.save()
l=Subject('labour','AU syllabus pp. 48–50; assignments p. 2; mid-sems pp. 3–4. Historical exam provisions explicitly labelled: Trade Unions Act 1926, Standing Orders Act 1946 and ID Act 1947 repealed effective 21 Nov 2025; IRC 2020 s104 savings and transitional arrangements apply. Source: Gazette S.O. 465(E), 2 Feb 2026, https://egazette.gov.in/WriteReadData/2026/269764.pdf ; updated code https://indiacode.gov.in/server/api/core/bitstreams/3445e64d-acb1-432d-9684-028ab37cb788/content . Check applicable rules and dates.')
l.sections('Constitution of India','''
a19|Article 19(1)(c)|Freedom of association|Right to form associations or unions; subject to Article 19(4).
a23|Article 23|Forced labour|Prohibits trafficking, begar and other forms of forced labour.
a39|Articles 38, 39, 41–43A|Labour welfare|Directive principles on livelihood, just work conditions, living wage and worker participation.''')
l.sections('Trade Unions Act, 1926 (historical syllabus law)','''
tu2|Section 2(h)|Trade union|Combination primarily regulating relations between workers and employers or related trade relations.
tu4|Sections 4–9|Registration|Application by at least seven members, subject to membership threshold for workers' union; rules, particulars and certificate.
tu13|Section 13|Incorporation|Registered union becomes body corporate with perpetual succession and capacity to sue and be sued.
tu15|Sections 15–16|Union funds|General funds for permitted objects; separate political fund with voluntary contributions.
tu17|Sections 17–18|Immunities|Limited protection for conspiracy and civil proceedings in furtherance of trade dispute; not blanket protection for crime.
tu21|Sections 21–22|Members and office-bearers|Eligibility of minors and office-bearers and industry connection requirements.
tu24|Sections 24–28|Amalgamation, dissolution and returns|Statutory procedures, notice and reporting.''')
l.sections('Industrial Employment (Standing Orders) Act, 1946 (historical syllabus law)','''
so3|Sections 3–5|Draft and certification|Employer submits draft standing orders; certifying authority considers conformity, fairness and reasonableness.
so6|Sections 6–10|Appeal and modification|Appeal, commencement, posting and statutory modification procedure.
so10a|Section 10A|Subsistence allowance|Statutory allowance during suspension pending investigation or inquiry.
so13a|Section 13A|Interpretation|Labour Court decides questions of application or interpretation of certified standing orders.''')
l.sections('Industrial Disputes Act, 1947 (historical syllabus law)','''
idj|Section 2(j)|Industry|Historical statutory definition interpreted in Bangalore Water Supply.
idk|Sections 2(k), 2A|Industrial dispute|Dispute connected with employment, non-employment, terms or conditions; individual dismissal etc deemed industrial dispute.
ids|Section 2(s)|Workman|Includes specified manual, skilled, technical, operational, clerical or supervisory work, subject to exclusions.
iddefs|Sections 2(kkk), 2(l), 2(oo), 2(q), 2(cc)|Lay-off, lockout, retrenchment, strike, closure|Distinct definitions; test each before applying remedy.
id3|Sections 3–10|Dispute machinery|Works committees, conciliation, courts and tribunals, reference for adjudication.
id10a|Section 10A|Voluntary arbitration|Parties may refer dispute by written agreement subject to statutory conditions.
id11a|Section 11A|Dismissal review|Adjudicator can set aside unjustified dismissal or substitute appropriate relief.
id18|Sections 18–19|Binding settlements and awards|Different binding scope for private and conciliation settlements; period of operation.
id22|Sections 22–24|Strike and lockout restrictions|Public utility notice and timing, general prohibitions, illegality.
id25c|Sections 25A–25E|Lay-off compensation|Eligible workers receive statutory compensation, normally 50% basic wages plus DA, subject to exclusions.
id25f|Section 25F|Retrenchment conditions|For eligible workmen, notice or pay, compensation and government notice as prescribed.
id25g|Sections 25G–25H|Retrenchment order and re-employment|Ordinarily last come first go; preference for retrenched workers on re-employment.
id25fff|Section 25FFF|Closure compensation|Compensation for eligible workers on closure, subject to exceptions.
id25k|Sections 25K–25R|Special provisions|Additional permission requirements for covered establishments under Chapter V-B; threshold and state amendments matter.
id25t|Sections 25T–25U|Unfair labour practice|Prohibition and penalties for scheduled unfair labour practices.
id33|Sections 33, 33A|Pending proceedings safeguards|Permission or approval depending on action and connection to dispute; protected workmen have special safeguards.''')
l.sections('Industrial Relations Code, 2020 (effective 21 November 2025)','''
ir2|Section 2|Definitions|Use Code definitions of industry, worker, industrial dispute, strike, lockout and retrenchment for current-law questions.
ir6|Sections 6–12|Trade union registration|Criteria, constitution, registration/cancellation, appeal and incorporation.
ir14|Section 14|Negotiating union or council|Recognition of negotiating union or council under statutory support thresholds.
ir15|Sections 15–18|Funds and immunities|Fund objects, limited civil and conspiracy immunity and enforceability of agreements.
ir24|Sections 24–26|Amalgamation and dissolution|Change of name, amalgamation, dissolution and annual returns.
ir28|Sections 28–39|Standing orders|Chapter applies to covered establishments; model orders, draft, certification and modification.
ir4|Sections 3–4|Bipartite forums|Works committee and grievance redressal committee.
ir42|Section 42|Voluntary arbitration|Written voluntary reference of industrial disputes to arbitration.
ir43|Sections 43–54|Conciliation and tribunals|Conciliation officers, industrial tribunals, national tribunal and adjudicatory procedure.
ir57|Sections 57–58|Binding effect and duration|Persons bound and period of settlements and awards.
ir62|Sections 62–64|Strikes and lockouts|Notice and timing restrictions under Code, illegality and financial aid.
ir67|Sections 65–69|Lay-off|Application, continuous service, compensation and exceptions.
ir70|Sections 70–72|Retrenchment|Conditions precedent, procedure and re-employment.
ir75|Sections 74–75|Closure|Notice of intended closure and compensation.
ir77|Sections 77–82|Special provisions|Prior permission regime for covered establishments, generally 300 or more workers subject to applicable notification.
ir83|Section 83|Worker re-skilling fund|Fund for retrenched workers as prescribed.
ir84|Section 84|Unfair labour practices|Prohibits unfair labour practices under the Code.
ir104|Section 104|Repeal and savings|Legacy Acts repealed; saved actions and transitional authorities continue as provided.''' )
l.cases('''
allindia|All India Bank Employees' Association v. National Industrial Tribunal|1962|SC|a19|Bank employees challenged restrictions affecting union activities.|The Court distinguished the freedom to form a union from guaranteed achievement of its aims.|Article 19(1)(c) does not itself guarantee collective bargaining, recognition or strike.
 b r|B.R. Singh v. Union of India|1990|SC|a19,id22|Employees faced action connected with industrial protest.|The Court discussed the importance of collective action while recognising statutory restrictions.|Strike is a significant industrial weapon, not an unrestricted fundamental right.
pudr|People's Union for Democratic Rights v. Union of India|1982|SC|a23,a39|Workers on Asian Games projects were paid below statutory minimum wages.|The Court enforced labour protections under Article 23.|Labour for less than minimum wage due to economic compulsion can be forced labour.
sanjit|Sanjit Roy v. State of Rajasthan|1983|SC|a23|Famine relief workers were paid below minimum wage.|The Court held relief work did not justify payment below minimum wage.|Public welfare projects cannot evade Article 23 wage protection.
bandhua|Bandhua Mukti Morcha v. Union of India|1984|SC|a23,a39|PIL alleged bonded labour in stone quarries.|The Court directed investigation and enforcement of statutory protections.|State must identify and release bonded labour and enforce welfare laws.
 rangaswami|Rangaswami v. Registrar of Trade Unions|1962|Madras High Court|tu2,tu4|Employees of the Raj Bhavan sought trade union registration.|The Court upheld refusal of registration because the employment did not fall within the relevant historical trade or industry requirement.|Historical registration depends on statutory character of the employment.
 balmer|Balmer Lawrie Workers' Union v. Balmer Lawrie & Co.|1985|SC|tu4,a19|A dispute arose over recognition and representation of unions.|The Court examined the validity of recognition arrangements.|Statutory recognition and the right to form a union are distinct.
 food|Food Corporation of India Staff Union v. Food Corporation of India|1995|SC|a19,ir14|Rival unions sought recognition as representative union.|The Court prescribed a secret ballot procedure in that dispute.|Democratic assessment of representative support can resolve recognition disputes.
rohtas|Rohtas Industries Ltd. v. Rohtas Industries Staff Union|1976|SC|tu17,id22|An arbitral award imposed damages following a strike.|The Court scrutinised and set aside the damages award.|Strike illegality alone does not automatically justify an award of tort damages.
herbert|Herbertsons Ltd. v. Workmen|1977|SC|id18|A negotiated settlement was challenged by workers.|The Court evaluated the settlement as a whole.|A fair collective settlement should not be dissected clause by clause.
 barauni|Barauni Refinery Pragatisheel Shramik Parishad v. Indian Oil Corporation|1991|SC|id18|A union disputed terms covered by an existing settlement.|The Court recognised its binding effect.|A conciliation settlement binds the statutory class, including non-signatories.
bangalore|Bangalore Water Supply & Sewerage Board v. A. Rajappa|1978|SC|idj|Employees of statutory and service organisations raised industrial jurisdiction issues.|The Court adopted the broad triple test under the historical ID Act.|Systematic activity, employer-worker cooperation and production or distribution of goods or services to satisfy human wants ordinarily indicate industry, subject to exceptions.
dimakuchi|Workmen of Dimakuchi Tea Estate v. Management of Dimakuchi Tea Estate|1958|SC|idk|Workers espoused a dispute about a dismissed medical officer.|The Court examined the relationship between workers and the person concerned.|An industrial dispute concerning any person requires a direct or substantial interest of workmen.
 bombay|Bombay Union of Journalists v. The Hindu|1961|SC|idk|A dismissal dispute was espoused by a union.|The Court considered whether sufficient collective support existed.|Under the historical rule, a personal dispute required valid espousal except where statute deems it industrial.
h r|H.R. Adyanthaya v. Sandoz (India) Ltd.|1994|SC|ids|Medical representatives claimed workman status.|The Court examined the nature of their actual duties.|A worker must fall within a specified category; absence of managerial duties alone is insufficient.
 burmah|Burmah Shell Oil Storage and Distribution Co. v. Burmah Shell Management Staff Association|1970|SC|ids|Management staff disputed classification as workmen.|The Court examined dominant duties rather than job designations.|Actual principal functions determine workman status.
 s k|S.K. Verma v. Mahesh Chandra|1983|SC|ids|An LIC development officer sought industrial relief.|The Court treated the duties in that case as covered.|Determine workman status by actual duties; read with later H.R. Adyanthaya qualifications.
 grindlays|Grindlays Bank Ltd. v. Central Government Industrial Tribunal|1980|SC|id3|A tribunal passed an ex parte award and an application sought to set it aside.|The Court recognised incidental procedural power.|Tribunal may set aside an ex parte award in proper circumstances.
 ram|Ram Avtar Sharma v. State of Haryana|1985|SC|id3|Government refused to refer a dispute on merits.|The Court restricted the government's role at reference stage.|Reference is administrative; government should not adjudicate disputed merits.
 syndicate|Syndicate Bank v. K. Umesh Nayak|1994|SC|id22|Bank workers claimed wages for strike period.|The Court held both legality and justification relevant.|Strike wages generally require a strike to be legal and justified.
 t k|T.K. Rangarajan v. Government of Tamil Nadu|2003|SC|a19,id22|Government employees struck work and faced dismissal.|The Court held government servants had no fundamental right to strike.|Freedom of association does not imply an unrestricted right to strike.
 crompton|Crompton Greaves Ltd. v. Workmen|1978|SC|id22|Workers claimed wages for strike days.|The Court assessed legal and justified nature of the strike.|Wages for strike period depend on legality and justification.
 bharat|Bharat Sugar Mills Ltd. v. Jai Singh|1961|SC|iddefs,id11a|Workers were proceeded against for deliberately slowing production.|The Court treated deliberate go-slow as serious misconduct.|Go-slow is distinct from ordinary strike and can justify disciplinary action.
 kairbetta|Kairbetta Estate v. Rajamanickam|1960|SC|iddefs,id25c|Work ceased amid an industrial dispute and the character of cessation was disputed.|The Court distinguished lockout from lay-off.|Lockout is an employer's industrial weapon; lay-off arises from specified operational inability.
 firestone|Workmen of Firestone Tyre & Rubber Co. v. Management|1973|SC|id11a|Dismissal disputes raised scope of adjudicator's powers under Section 11A.|The Court explained review of evidence and punishment.|Adjudicator may reappraise evidence and grant appropriate relief under Section 11A.
 sur|Sur Enamel and Stamping Works v. Workmen|1963|SC|id11a|Workers disputed validity of disciplinary inquiry.|The Court identified procedural requirements of a fair domestic inquiry.|Notice, evidence, opportunity to challenge and an impartial decision are essential.
 cooper|Cooper Engineering Ltd. v. P.P. Mundhe|1975|SC|id11a|A dismissal dispute raised validity of domestic inquiry.|The Court directed inquiry validity to be determined as a preliminary issue.|Resolve inquiry validity before proceeding to merits when appropriate.
 buckingham|Buckingham and Carnatic Co. Ltd. v. Venkatiah|1964|SC|so3|A worker's absence was treated under standing orders.|The Court examined the binding effect and interpretation of standing orders.|Certified standing orders regulate service terms subject to their proper construction.
 western|Western India Match Co. Ltd. v. Workmen|1973|SC|so3|A private service agreement conflicted with certified standing orders.|The Court gave precedence to the standing orders.|Inconsistent individual contractual terms cannot override binding standing orders.
 glaxo|Glaxo Laboratories (India) Ltd. v. Presiding Officer, Labour Court|1984|SC|so3,id11a|Workers faced disciplinary action for alleged misconduct outside the workplace.|The Court construed misconduct provisions strictly.|Disciplinary penalty must be founded on applicable standing orders and their scope.
 dk|D.K. Yadav v. J.M.A. Industries Ltd.|1993|SC|so3,id11a|Employment was treated as terminated for absence without opportunity of hearing.|The Court required fair procedure.|Termination with civil consequences under standing orders must respect natural justice.
 jaipur|Jaipur Zila Sahakari Bhoomi Vikas Bank v. Ram Gopal Sharma|2002|SC|id33|Dismissal during pending proceedings lacked effective statutory approval.|The Court held the dismissal inoperative without required approval.|Section 33(2)(b) approval is mandatory where applicable.
 sundara|State Bank of India v. N. Sundara Money|1976|SC|id25f,iddefs|Temporary employment ended and the worker claimed retrenchment protection.|The Court broadly interpreted termination by employer under then Section 2(oo).|Retrenchment can cover termination beyond surplus labour, subject to statutory exceptions.
 punjab|Punjab Land Development and Reclamation Corp. v. Presiding Officer, Labour Court|1990|SC|id25f,iddefs|Multiple termination disputes raised meaning of retrenchment.|The Constitution Bench affirmed broad statutory meaning.|Termination by employer for any reason is retrenchment unless within statutory exclusions.
 pramod|Pramod Jha v. State of Bihar|2003|SC|id25f|Retrenched workers challenged timing of compensation.|The Court stressed compliance at retrenchment.|Notice pay and retrenchment compensation must be tendered as required before or at termination.
 pipraich|Pipraich Sugar Mills Ltd. v. Pipraich Sugar Mills Mazdoor Union|1957|SC|id25fff|A sugar mill closed and workers claimed relief.|The Court distinguished closure from retrenchment under then law.|Genuine closure differs from termination of surplus labour in a continuing undertaking; later statutory compensation provisions matter.
 excel|Excel Wear v. Union of India|1978|SC|id25k|Employers challenged the then restrictions on closure.|The Court invalidated the then Section 25O as unreasonable.|Right to close a business is subject to reasonable regulation; later amended provisions must be separately assessed.
 orissa|Orissa Textile and Steel Ltd. v. State of Orissa|2002|SC|id25k|Amended prior-permission provisions for closure were challenged.|The Court upheld amended Section 25O.|Reasonable closure regulation with safeguards may be constitutional.
'''.replace('\n ','\n').replace('b r|','br|').replace('h r|','hr|').replace('s k|','sk|').replace('t k|','tk|'))
l.topics('''
union|Trade union: meaning, movement and objectives|M|AB|From exploitation to collective organisation; historical movement and modern role.|tu2,a19,ir6|allindia,rangaswami|balmer
registration|Trade union registration|M|ABC|Membership, rules, application, certificate and cancellation; distinguish historical Act and Code.|tu4,tu13,ir6|rangaswami,balmer|allindia
rights|Union rights, liabilities, funds and immunity|M|ABC|Legal personality, permissible funds, limited civil and criminal immunities.|tu13,tu15,tu17,tu21,ir15|rohtas,allindia|
amalgamation|Amalgamation and dissolution|I|AB|Notice, approval and winding up of union; statutory procedure.|tu24,ir24||
recognition|Recognition and multiplicity of unions|M|ABC|Distinguish registration from representative status; inter-union rivalry and negotiating union.|tu4,a19,ir14|food,balmer|allindia
bargaining|Collective bargaining|M|ABC|Negotiation at plant, industry or national level, conditions for success, benefits and limits.|id18,ir14|herbert,barauni|br
negotiation|Negotiation and pressure techniques|I|AB|Bargaining, work-to-rule, go-slow, strikes and lockouts; distinguish legality.|id22,ir62|br,bharat|syndicate
industry|Definition of industry|M|ABC|Historical triple test and exclusions; distinguish new Code definition.|idj,ir2|bangalore|
dispute|Industrial dispute and individual dispute|M|ABC|Employment-related dispute and statutory deeming for individual termination.|idk,ir2|dimakuchi,bombay|
workman|Workman and worker|M|ABC|Dominant duties and statutory exclusions; distinguish historical and Code definitions.|ids,ir2|hr,burmah|sk
strike|Strike: kinds, restrictions and wages|M|ABC|Collective cessation or refusal to work; legality, justification and notice restrictions.|iddefs,id22,ir62|syndicate,crompton,tk|br,rohtas
lockout|Lockout versus strike and lay-off|M|ABC|Employer temporary closing or suspension; test purpose and conditions.|iddefs,id22,ir62|kairbetta,syndicate|
goslow|Go-slow, work-to-rule and gherao|M|AC|Deliberate reduction in production differs from complete cessation; misconduct depends on facts.|iddefs,id11a|bharat|
layoff|Lay-off and compensation|M|ABC|Inability or refusal to provide work on specified grounds, eligible workers and compensation.|iddefs,id25c,ir67|kairbetta|
retrenchment|Retrenchment: meaning and conditions|M|ABC|Termination subject to exclusions; notice, compensation, order and re-employment.|iddefs,id25f,id25g,ir70|sundara,punjab,pramod|
closure|Closure and special permission|M|ABC|Permanent closure, compensation and covered-establishment permission.|id25fff,id25k,ir75,ir77|excel,orissa,pipraich|
machinery|Dispute settlement machinery|M|AB|Works committees, conciliation, labour courts and tribunals; historical versus Code forums.|id3,ir4,ir43|ram,grindlays|
reference|Reference and voluntary arbitration|I|ABC|Government reference limits and consensual statutory arbitration.|id3,id10a,ir42,ir43|ram,rohtas|
award|Awards and settlements: binding effect|M|ABC|Distinguish conciliation settlement from private agreement and judicial review.|id18,ir57|herbert,barauni,grindlays|
standing|Standing orders and certification|M|ABC|Model orders, certification, modification and statutory service conditions.|so3,so6,so13a,ir28|western,buckingham|glaxo
misconduct|Misconduct and disciplinary action|M|ABC|Charge must fit applicable service rules; proportionate punishment and fair procedure.|so3,id11a|glaxo,bharat,dk|
enquiry|Domestic enquiry and natural justice|M|ABC|Charge-sheet, notice, evidence, cross-examination, representation, impartial officer and reasons.|id11a,so3|sur,dk,firestone|cooper
tribunal-powers|Review of dismissal and punishment|M|ABC|Historical Section 11A adjudicator powers, evidentiary review and relief.|id11a,ir43|firestone,cooper|sur
protected|Protected workmen and pending proceedings|M|ABC|Permission versus approval; statutory safeguards during pending disputes.|id33|jaipur|
unfair|Unfair labour practices|I|ABC|Victimisation, coercion and scheduled practices prohibited.|id25t,ir84|allindia,jaipur|
welfare|Labour welfare: laissez-faire to welfare State|M|AB|Capital conflict, exploitation, contractual status and social welfare protections.|a23,a39|pudr,bandhua,sanjit|
ilo|International Labour Standards and ILO|I|AB|Tripartism, conventions, recommendations, ratification and national implementation.|a39||
unorganised|Unorganised and vulnerable labour|I|AB|Low bargaining power, precarious employment and constitutional protection.|a23,a39|pudr,bandhua|
code|Industrial Relations Code 2020 and transition|M|AB|Current framework for union, standing orders and disputes; legacy exam laws repealed subject to savings.|ir2,ir6,ir14,ir28,ir62,ir70,ir77,ir83,ir104||
''')
l.problems('''
union-form|Workers organise a union|75 out of 150 workers apply for union registration; employer objects.|registration|tu4|allindia|Under historical law check minimum members and documents; employer objection alone is no bar. For current law apply Code s6 and registration procedure.
slow|Deliberate go-slow|Workers reduce production from 1000 to 400 units but continue attending work.|goslow|iddefs|bharat|Go-slow differs from cessation; deliberate misconduct may justify discipline only after fair process.
dismiss|Dismissal without enquiry|Worker dismissed for alleged theft without charge-sheet or opportunity to respond.|enquiry|id11a|sur|Domestic enquiry is defective; adjudicator may examine evidence and appropriate relief; do not assume automatic reinstatement.
 exploitation|Exploitation and freedom of association|Factory owner requires long hours, low wages and threatens union supporters.|welfare|a23|pudr|Check applicable wage and hours statutes and forced labour where economic compulsion exists. Freedom to form unions is protected; apply relevant unfair practice rules.
industry-prob|Municipal water service|Workers in a public water supply undertaking seek industrial remedies.|industry|idj|bangalore|For historical law apply triple test and distinguish strictly sovereign functions. Apply Code definition separately for current facts.
strike-wage|Strike wages|Workers demand wages for a strike despite statutory notice violation.|strike|id22|syndicate|Check legality and justification; both ordinarily required for wages. Under current law use Code s62.
retrench-prob|Termination without compensation|Eligible worker is retrenched without statutory notice or compensation.|retrenchment|id25f|pramod|Determine retrenchment and continuous service, then apply conditions precedent; current Code s70 applies to contemporary events.
closure-prob|Closure without permission|Covered industrial establishment closes without obtaining required permission.|closure|id25k|orissa|Verify coverage and applicable threshold, permission and compensation rules; contemporary Code s77–80 differs from legacy framework.
approval|Dismissal during pending dispute|Employer dismisses worker for unrelated misconduct during industrial proceeding but omits required approval.|protected|id33|jaipur|Under legacy Section 33(2)(b), approval requirement where applicable is mandatory; absent approval dismissal is inoperative.
'''.replace('\n ','\n'))
l.save()
c=Subject('company','AU syllabus pp. 52–53; assignments p. 3; mid-sems pp. 5–6. Companies Act 2013 as amended; historical cases under earlier statutes are doctrinal illustrations. The syllabus lists older winding-up modes and statement in lieu of prospectus: distinguish historical law from current NCLT winding up and IBC liquidation (India Code https://www.indiacode.nic.in/bitstream/123456789/2114/5/A2013-18.pdf).')
c.sections('Companies Act, 2013','''
s2|Section 2|Key definitions|Company, private/public, government, foreign, holding/subsidiary, share, debenture and related definitions.
s3|Sections 3–7|Formation and incorporation|Persons, memorandum, articles and registration; Section 7 deals with incorporation and false particulars.
s4|Section 4|Memorandum of association|Name, registered office State, objects, liability, capital and subscription clauses as applicable.
s5|Section 5|Articles of association|Internal management regulations and possible entrenchment provisions.
s6|Section 6|Act overrides memorandum and articles|Inconsistent provisions in constitution, agreements or resolutions are ineffective.
s9|Section 9|Effect of registration|Body corporate with perpetual succession, property, contracting and litigation capacity.
s10|Section 10|Binding effect|Registered memorandum and articles bind company and members as statutory covenant.
s13|Sections 13–14|Alteration of memorandum and articles|Special resolution and prescribed approvals or procedures where required.
s23|Sections 23–26|Issue of securities and prospectus|Public offer, private placement and prospectus disclosures subject to applicable rules and SEBI law.
s34|Sections 34–35|Misstatements in prospectus|Criminal and civil consequences for misleading prospectus, subject to statutory defences.
s39|Section 39|Allotment|Minimum subscription, application money and allotment reporting requirements.
s42|Section 42|Private placement|Offer to identified persons with statutory restrictions; no public solicitation.
s43|Sections 43–48|Share capital and share certificate|Equity/preference shares; certificate prima facie title under s46; voting and class rights.
s49|Sections 49–51|Calls and dividends proportionate|Uniform calls on same class; permitted advance payment and proportionate dividend arrangements.
s52|Sections 52–54|Premium, discount and sweat equity|Premium account restrictions; discount prohibited subject to statutory exceptions.
s55|Section 55|Preference shares|Conditions for issue and redemption; no irredeemable preference shares.
s56|Sections 56–59|Transfer and transmission|Transfer instrument, refusal appeals and register rectification; public securities generally freely transferable.
s61|Sections 61–63|Alteration, rights and bonus issue|Capital alteration, further issue including rights and bonus requirements.
s66|Section 66|Reduction of capital|Special resolution and Tribunal confirmation with creditor safeguards.
s68|Sections 68–70|Buy-back|Permitted buy-back subject to statutory sources, limits and restrictions.
s71|Section 71|Debentures|Issue and conversion, security, trustees and remedies as applicable.
s77|Sections 77–87|Registration of charges|Register company-created charges; unregistered charge generally not recognised by liquidator or creditors.
s88|Sections 88–90|Registers and beneficial ownership|Membership registers and beneficial interest disclosures.
s96|Sections 96–100|General meetings|AGM and EGM requirements; members may requisition EGM under conditions.
s101|Sections 101–105|Notice, quorum and proxies|Notice and explanatory statement, quorum and proxy rights.
s107|Sections 107–110|Voting|Show of hands, electronic voting, poll and postal ballot as applicable.
s114|Sections 114–118|Resolutions and minutes|Ordinary/special resolutions, filing where required and meeting minutes.
s123|Sections 123–127|Dividends|Permitted sources, payment and unpaid dividend/IEPF rules.
s128|Sections 128–137|Accounts and financial statements|Books, financial statements, Board report and filing.
s139|Sections 139–148|Audit|Appointment, removal, eligibility, duties and prohibited services.
s149|Sections 149–152|Board and appointment|Composition, independent directors where applicable, appointment and selection.
s164|Sections 164–169|Disqualification, duties and removal|Disqualifications, duties s166, vacation, resignation and removal.
s173|Sections 173–175|Board meetings|Frequency, notice, quorum and circulation resolutions.
s177|Sections 177–178|Board committees|Audit and nomination/remuneration committees where applicable.
s179|Sections 179–180|Board powers and borrowing|Board authority and matters requiring member approval where applicable.
s184|Sections 184–188|Conflicts, loans and related parties|Disclosure of interest and restrictions/approvals for loans, investments and related-party transactions.
s196|Sections 196–197|Managerial personnel and remuneration|Appointment and remuneration rules for covered companies.
s206|Sections 206–229|Inspection and investigation|Registrar inquiry, inspection, investigation and SFIO framework.
s230|Sections 230–232|Compromise and amalgamation|Tribunal-sanctioned arrangements, class approval and merger procedure.
s233|Sections 233–234|Fast-track and cross-border merger|Special routes subject to eligibility and prescribed requirements.
s241|Sections 241–244|Oppression and mismanagement|Member remedies and Tribunal powers; eligibility and waiver.
s245|Section 245|Class action|Members/depositors may seek prescribed relief subject to conditions.
s248|Section 248|Strike-off|Removal of company name subject to statutory grounds and process.
s270|Sections 270–273|Winding up by Tribunal|Current statutory grounds and petition; inability to pay debts no longer a standalone s271 ground.
s275|Sections 275–283|Company liquidator|Appointment, reports, effects of winding up order and custody.
s326|Sections 326–327|Preferential payments|Overriding preferential and other preferential payments in Companies Act winding up; IBC has separate waterfall.
s361|Sections 361–365|Summary liquidation|Summary procedure in eligible cases.
s375|Sections 375–378|Unregistered companies|Winding up of unregistered companies in statutory circumstances.
s379|Sections 379–393|Foreign companies|Compliance and disclosure obligations for foreign companies with Indian business presence.
s408|Sections 408–421|NCLT and NCLAT|Constitution, jurisdiction and appellate framework.
s447|Section 447|Fraud|Punishment for corporate fraud under statutory conditions.''')
c.sections('Specific Relief Act, 1963','''
sra|Sections 15(h), 19(e)|Pre-incorporation contracts|Specific enforcement by or against company if warranted by terms of incorporation and accepted with acceptance communicated.''')
c.sections('Insolvency and Bankruptcy Code, 2016','''
ibc|Sections 7, 9, 10|Corporate insolvency initiation|Financial creditor, operational creditor or corporate applicant may initiate subject to statutory requirements.
ibc33|Sections 33, 53|Liquidation and waterfall|Liquidation in specified circumstances and statutory priority distribution.
ibc59|Section 59|Voluntary liquidation|Corporate person without default may initiate voluntary liquidation subject to conditions.''')
c.cases('''
salomon|Salomon v. A. Salomon & Co. Ltd.|1897|UK|s9|A sole trader incorporated his business and held most shares and secured debentures; creditors sought personal liability.|House of Lords upheld separate corporate personality and the company's obligations.|A validly incorporated company is separate from its members even if one person controls it.
lee|Lee v. Lee's Air Farming Ltd.|1961|PC|s9|Controlling shareholder and director also worked as pilot and died in an accident.|The Board recognised a valid employment relationship with the company.|A controller can contract with the distinct corporate entity.
 macaura|Macaura v. Northern Assurance Co. Ltd.|1925|UK|s9|Shareholder insured timber owned by his company in his own name.|Insurance claim failed for lack of his own insurable interest.|Shareholders do not own corporate assets merely by owning shares.
 bacha|Bacha F. Guzdar v. CIT|1955|SC|s9,s123|Shareholder claimed dividend from a tea company was agricultural income.|Court distinguished company income from shareholder dividend.|Shareholder has no proprietary interest in company's underlying assets.
 gilford|Gilford Motor Co. Ltd. v. Horne|1933|UK|s9|Former employee used a company to circumvent a non-solicitation covenant.|Injunction extended to the company used as a device.|Veil may be disregarded to prevent evasion of an existing legal obligation.
 jones|Jones v. Lipman|1962|UK|s9|Vendor transferred contracted land to his company to avoid specific performance.|Court ordered specific performance against vendor and company.|Company cannot be used as a mask to evade an existing obligation.
 lic|LIC of India v. Escorts Ltd.|1986|SC|s9|Dispute over share purchases and corporate control raised separate personality issues.|Court discussed circumstances for looking behind corporate personality.|Veil lifting depends on statute, fraud, improper conduct or other recognised grounds, not mere control.
 dda|Delhi Development Authority v. Skipper Construction Co.|1996|SC|s9,s447|Corporate entities were used in fraudulent dealings to evade obligations.|Court looked beyond corporate structures to prevent fraud.|Corporate form cannot shield fraud or defeat justice.
 ashbury|Ashbury Railway Carriage and Iron Co. v. Riche|1875|UK|s4|Company contracted to finance railway construction outside its objects.|Contract was held ultra vires and incapable of shareholder ratification.|Act beyond company's objects is void under the classic doctrine.
 lakh|A. Lakshmanaswami Mudaliar v. LIC of India|1963|SC|s4,s6|Company funds were donated to a trust without sufficient connection to authorised objects.|Court held donation beyond corporate powers.|Corporate funds must be applied to authorised objects and reasonably incidental purposes.
 attorney|Attorney-General v. Great Eastern Railway Co.|1880|UK|s4|Statutory corporation's incidental activities were questioned.|Court accepted powers reasonably incidental to authorised purposes.|Express objects include powers reasonably incidental to their fulfilment.
 eley|Eley v. Positive Government Security Life Assurance Co.|1876|UK|s10|Articles named a solicitor who sued to enforce the appointment.|Court rejected claim based solely on articles in outsider capacity.|Articles bind members in membership capacity, not every outsider right.
 hickman|Hickman v. Kent or Romney Marsh Sheep-Breeders' Association|1915|UK|s10|Member brought proceedings despite articles requiring arbitration.|Court enforced arbitration requirement against member.|Articles bind company and members concerning membership rights.
 allen|Allen v. Gold Reefs of West Africa Ltd.|1900|UK|s13|Company altered articles to extend lien on shares.|Alteration was upheld under bona fide benefit test.|Articles may be altered bona fide for benefit of company as a whole.
 kotla|Kotla Venkataswamy v. Chinta Ramamurthy|1934|Madras High Court|s5,s10|Mortgage lacked signatures required by registered articles.|Company was not bound by the defective execution.|Outsider is deemed aware of public constitutional documents and obvious non-compliance.
 turq|Royal British Bank v. Turquand|1856|UK|s5,s179|Company borrowed under authority requiring an internal resolution; lender could not see whether it passed.|Court protected lender acting within apparent authority.|Outsiders may assume internal formalities have been complied with.
 mahony|Mahony v. East Holyford Mining Co.|1875|UK|s5|Bank dealt with apparent directors whose appointments were defective.|Court protected dealings with officers appearing duly appointed.|Outsider may assume regularity of internal appointments.
 howard|Howard v. Patent Ivory Manufacturing Co.|1888|UK|s5,s179|Directors advanced money knowing borrowing required shareholder approval.|Protection was denied beyond authorised amount.|Indoor management does not protect persons with actual knowledge of irregularity.
 ruben|Ruben v. Great Fingall Consolidated|1906|UK|s5,s46|Secretary issued a share certificate bearing forged signatures.|Company was not bound by forgery.|Indoor management does not validate forgery.
 anand|Anand Bihari Lal v. Dinshaw & Co.|1942|Allahabad High Court|s5,s179|Accountant purported to transfer company property without evident authority.|Court denied protection to purchaser.|Suspicious or clearly unusual authority requires inquiry.
 derry|Derry v. Peek|1889|UK|s34|Prospectus stated company could use steam power, but required consent was not obtained.|Fraud claim failed without proof of fraudulent intent.|Common-law deceit requires knowing falsity, lack of belief or recklessness; statutory liability may be broader.
 reese|Reese River Silver Mining Co. v. Smith|1869|UK|s34|Investor subscribed after misleading statements about mining property.|Rescission was allowed.|Material prospectus misrepresentation inducing subscription can justify rescission.
 edg|Edgington v. Fitzmaurice|1885|UK|s34|Directors misrepresented intended use of subscription money.|Court treated dishonest statement of intention as misstatement of fact.|False intention can be actionable misrepresentation if it materially induces investment.
 kelner|Kelner v. Baxter|1866|UK|sra|Promoters contracted to buy wine for company not yet incorporated.|Promoters were personally liable on construction of contract.|Nonexistent company cannot contract through agents or ratify at common law; statutory adoption is distinct.
 erlanger|Erlanger v. New Sombrero Phosphate Co.|1878|UK|s3|Promoters acquired property and resold at profit to company without adequate independent disclosure.|Rescission was allowed.|Promoters owe fiduciary duties and must disclose material interests and profits.
 gluck|Gluckstein v. Barnes|1900|UK|s3|Promoters disclosed one profit but concealed an additional gain from discounted securities.|Court required accounting for secret profit.|Promoters must disclose all material secret profits to an independent company body or members.
 moti|Moti Lal v. Karrabuldin|1897|PC|s56|A transfer of shares was disputed in light of registration formalities.|The effect of transfer and registration was considered.|Distinguish contractual transfer rights from membership recorded in the register.
 bajaj|Bajaj Auto Ltd. v. N.K. Firodia|1971|SC|s56|Directors refused registration of share transfers under articles.|Court required exercise of discretion in good faith for proper company purposes.|Refusal to register transfer cannot be arbitrary or motivated by collateral interests.
 rangaraj|V.B. Rangaraj v. V.B. Gopalakrishnan|1992|SC|s5,s56|Private arrangement restricted share transfers beyond articles.|Court held restrictions not in articles not binding in the manner claimed.|Distinguish corporate enforceability of transfer restrictions from inter-party contract; later law must be considered.
 dale|Dale & Carrington Investment Pvt. Ltd. v. P.K. Prathapan|2005|SC|s61,s164,s241|Managing director allotted shares to himself to obtain control.|Court set aside improper allotment.|Share issue power is fiduciary and cannot be used solely to acquire control.
 howard-smith|Howard Smith Ltd. v. Ampol Petroleum Ltd.|1974|PC|s61,s164|Directors issued shares to alter voting control during takeover contest.|Board held issue improper despite claimed good faith.|Directors must use share issue powers for proper purposes.
 regal|Regal (Hastings) Ltd. v. Gulliver|1942|UK|s164|Directors profited personally from shares acquired through their position.|They were required to account for profits.|Fiduciaries must account for profits obtained by reason of office absent proper authorisation.
 aberdeen|Aberdeen Railway Co. v. Blaikie Brothers|1854|UK|s184|Director had an interest in a contract with company.|Court applied strict conflict rule.|Director must avoid conflicts between duty and personal interest unless validly authorised.
 percival|Percival v. Wright|1902|UK|s164|Directors bought shares from shareholders without disclosing negotiations.|Court declined to impose general fiduciary duty directly to individual shareholders on those facts.|Directors ordinarily owe fiduciary duties to company; special relationships may alter duty.
 foss|Foss v. Harbottle|1843|UK|s241,s245|Minority shareholders sued for alleged wrong to company.|Court held company ordinarily proper plaintiff for corporate wrong.|Majority rule and proper plaintiff principle subject to recognised exceptions and statutory remedies.
 edwards|Edwards v. Halliwell|1950|UK|s241,s245|Union members challenged levy without prescribed special majority.|Action allowed despite internal majority rule.|Exceptions include infringement of personal rights, special majority failures and fraud on minority where applicable.
 shanti|Shanti Prasad Jain v. Kalinga Tubes Ltd.|1965|SC|s241|Shareholder alleged oppressive conduct in company management.|Court explained threshold of oppression.|Oppression requires burdensome, harsh and wrongful conduct involving lack of probity; mere disagreement insufficient.
 needle|Needle Industries (India) Ltd. v. Needle Industries Newey (India) Holding Ltd.|1981|SC|s241,s61|Share allotment and control dispute led to oppression petition.|Court distinguished illegality from oppression and fashioned equitable relief.|Not every illegal act is oppression; fairness and continuing conduct matter.
 tata|Tata Consultancy Services Ltd. v. Cyrus Investments Pvt. Ltd.|2021|SC|s241|Removal of executive chairman led to oppression and mismanagement claims.|Court set aside NCLAT relief on facts and statutory grounds.|Removal from office alone does not establish oppression; statutory conditions must be proved.
 miheer|Miheer H. Mafatlal v. Mafatlal Industries Ltd.|1997|SC|s230|Minority shareholder objected to proposed amalgamation scheme.|Court upheld scheme within limited sanction review.|Court checks statutory compliance, fairness and legality, not commercial wisdom of informed majority.
 hindustan|Hindustan Lever Employees' Union v. Hindustan Lever Ltd.|1995|SC|s230|Employees challenged merger and valuation.|Court examined fairness and statutory process.|Valuation is primarily expert judgment subject to review for unfairness or illegality.
 nclt|Union of India v. R. Gandhi, President, Madras Bar Association|2010|SC|s408|Tribunalisation of company jurisdiction was constitutionally challenged.|Court accepted tribunal framework subject to independence safeguards.|Company tribunals must preserve judicial independence and appropriate composition.
 ebrahimi|Ebrahimi v. Westbourne Galleries Ltd.|1973|UK|s270|Former partners operated through company and one was excluded from management.|Just and equitable winding up was granted.|Equitable considerations may apply in quasi-partnership companies.
 hindover|Hind Overseas Pvt. Ltd. v. Raghunath Prasad Jhunjhunwalla|1976|SC|s270|Shareholder sought winding up on just and equitable ground.|Court cautioned against winding up where alternative remedies exist and conditions absent.|Just and equitable winding up is exceptional, not a substitute for ordinary shareholder disputes.
 swiss|Swiss Ribbons Pvt. Ltd. v. Union of India|2019|SC|ibc,ibc33|IBC classification and process faced constitutional challenge.|Court upheld the core insolvency framework.|IBC prioritises resolution and revival rather than mere recovery; liquidation is last resort.
'''.replace('\n ','\n').replace('s5,s46','s5,s43'))
# Avoid uncertain transfer case: other, stronger authorities cover the doctrine.
c.d['cases']=[x for x in c.d['cases'] if x['id']!='moti']
c.topics('''
company|Company: meaning, characteristics and incorporation|M|ABC|Separate legal entity, perpetual succession, limited liability where applicable and registration.|s2,s3,s9|salomon,lee,bacha|macaura
personality|Corporate personality and perpetual succession|M|ABC|Company owns its assets and owes debts independently of shareholders.|s9|salomon,macaura,lee|bacha
veil|Lifting corporate veil|M|ABC|Recognised exceptions where company used for evasion, fraud or statute requires look-through.|s9,s447|gilford,jones,dda|lic
forms|Private, public, government, holding and subsidiary companies|M|AB|Compare statutory definitions, membership, transferability and legal structure.|s2,s3|salomon,lic|
moa|Memorandum and alteration|M|AB|Constitutional objects and clauses; special resolution and statutory procedure.|s4,s13|ashbury,lakh|attorney
aoa|Articles and binding force|M|ABC|Internal management regulations, statutory contract and alteration.|s5,s10,s13|hickman,eley,allen|
compare|MOA versus AOA|M|B|Objects and scope versus internal regulation; Act prevails over both.|s4,s5,s6,s10|ashbury,hickman|
ultra|Doctrine of ultra vires|M|ABC|Acts beyond objects versus irregular exercise of authorised power; classic doctrine and modern law.|s4,s6|ashbury,lakh,attorney|
notice|Constructive notice|M|ABC|Public documents deemed known; distinguish internal irregularities.|s4,s5,s10|kotla,turq|
indoor|Indoor management and exceptions|M|ABC|Outsider may assume internal formalities, except knowledge, suspicion, forgery and lack of authority.|s5,s179|turq,mahony,ruben|howard,anand,kotla
promoters|Promoters: status, duties and liability|M|ABC|Formation, fiduciary disclosure, secret profits and contracts before incorporation.|s3,sra|erlanger,gluck,kelner|
preinc|Pre-incorporation contracts|M|ABC|Nonexistent company cannot ratify at common law; Indian specific relief provisions may enable enforcement.|sra,s9|kelner|
prospectus|Prospectus: issue, contents and misstatement|M|ABC|Public offer disclosures, material misstatement, rescission and civil/criminal liability.|s23,s34|derry,edg,reese|
allotment|Allotment and private placement|I|ABC|Minimum subscription, application and lawful allotment; private placement conditions.|s39,s42,s61|dale,howard-smith|
shares|Shares, share capital and share certificate|M|AB|Equity and preference, certificate, voting, capital and shareholder rights.|s43,s55,s88|macaura,bacha|
transfer|Transfer and transmission of shares|M|ABC|Procedure, refusal and remedies; restrictions in private companies.|s56,s5|bajaj,rangaraj|
calls|Calls, forfeiture, surrender and lien|M|ABC|Valid calls under articles, payment obligations, forfeiture safeguards and lien.|s49,s5|allen|
premium|Issue at premium, discount and sweat equity|I|AB|Premium account restrictions; statutory exceptions to discount prohibition.|s52||
capital|Alteration, reduction, rights issue and buy-back|M|ABC|Share capital changes, creditor safeguards and proper purpose.|s61,s66,s68|dale,howard-smith|
directors|Directors: appointment, powers, duties and liability|M|ABC|Board management, eligibility, fiduciary duty, care, conflicts and proper purpose.|s149,s164,s179,s184|regal,aberdeen,dale|howard-smith,percival
meetings|Company meetings, quorum, proxy and voting|M|AB|AGM, EGM, notice, quorum, proxy, voting and resolutions.|s96,s101,s107,s114,s173||
managerial|Managing director, remuneration and committees|I|AB|Managerial appointment, remuneration and statutory committee governance.|s196,s177,s149||
dividend|Dividends and bonus shares|M|AB|Permitted sources, payment, unpaid dividend and IEPF; distinguish bonus capitalisation.|s123,s61|bacha|
audit|Accounts and auditors|M|AB|Books, financial statements, appointment, independence, duties and audit.|s128,s139||
borrow|Borrowing powers, charges and mortgages|M|ABC|Board and member approvals, charge registration and unauthorised borrowing.|s179,s77|turq,howard|
debentures|Debentures and floating charge|M|AB|Debt instrument, secured/unsecured issues, trustees, remedies and distinction from shares.|s71,s77|salomon|
majority|Majority rule and minority protection|M|ABC|Proper plaintiff rule, exceptions and statutory member remedies.|s241,s245|foss,edwards|needle
oppression|Oppression and mismanagement|M|ABC|Eligibility, oppressive conduct, prejudice and Tribunal remedial powers.|s241|shanti,needle,tata|dale
merger|Reconstruction and amalgamation|M|AB|Compromise, arrangement, merger, class approval and Tribunal sanction.|s230,s233|miheer,hindustan|
foreign|Foreign companies and multinationals|I|AB|Indian business presence, disclosures, technology collaborations and separate regulatory regimes.|s379,s2||
investigation|Investigation, defunct companies and strike-off|I|AB|Inspection, SFIO, fraud and removal of name from register.|s206,s248,s447|dda|
tribunals|NCLT and NCLAT|M|AB|Company and insolvency adjudication, appeals and tribunal independence.|s408|nclt|
winding|Winding up: grounds and modes|M|ABC|Tribunal winding up under amended Act; distinguish IBC insolvency and voluntary liquidation. Historical members/creditors winding-up modes not current Act procedure.|s270,ibc,ibc59|ebrahimi,hindover,swiss|
liquidator|Liquidator, contributories and preferential payments|I|AB|Appointment, custody, creditor distribution and distinct IBC waterfall.|s275,s326,ibc33|swiss|
unregistered|Winding up unregistered companies|I|A|Statutory grounds and procedure for qualifying unregistered bodies.|s375||
''')
c.problems('''
majority-debt|Majority shareholder sued personally|A holds 60% of a validly incorporated company; company incurs debt; creditor sues A personally merely because A controls it.|personality|s9|salomon|Company owes debt; ownership and control alone do not impose personal liability. Check guarantee, statutory liability or misuse separately.
veil-prob|Company used to evade restriction|A controls a company used as device to evade a statutory restriction applying to A.|veil|s9|gilford|Identify purpose and applicable statute; veil may be lifted for evasion or fraud, but mere control insufficient.
pre-contract|Promoter contracts before incorporation|A signs for proposed company; after incorporation company refuses to perform.|preinc|sra|kelner|Nonexistent principal cannot authorise agent; examine promoter liability and statutory conditions for specific enforcement after communicated acceptance.
call-prob|Unpaid call|Shareholder paid Rs 6 on Rs 10 share and refuses valid Rs 4 call.|calls|s49|allen|Valid call under articles creates obligation; enforce payment or follow proper forfeiture procedure with notice. Check class uniformity.
loan-prob|Missing internal borrowing resolution|Lender deals with board acting within apparent authority, but required internal resolution was not passed.|indoor|s179|turq|Absent knowledge, suspicion or forgery, outsider may assume internal regularity. Check external statutory restrictions separately.
forged|Forged certificate|Secretary issues certificate bearing forged signatures.|indoor|s43|ruben|Indoor management cannot cure forgery; investigate separate estoppel or statutory facts only if supported.
object|Contract outside objects|Company enters transaction wholly outside stated objects and shareholders unanimously approve.|ultra|s4|ashbury|Classic ultra vires company act cannot be ratified merely by members; distinguish incidental powers and lawful alteration for future transactions.
control|Director issues shares to himself|Director allots new shares primarily to acquire majority control.|directors|s164|dale|Fiduciary power must be used for proper purpose; allotment challenge and oppression remedy may be available.
misstate|False prospectus|Promoter/directors issue material false statement inducing subscription.|prospectus|s34|edg|Identify falsity, materiality, reliance and statutory defendants/defences; distinguish civil relief and criminal consequences.
minority|Minority challenges oppressive allotment|Majority arranges allotment allegedly to dilute minority and retain control.|oppression|s241|needle|Consider conduct, purpose, prejudice and eligibility for petition; not every illegality is oppression.
''')
c.save()
i=Subject('interpretation','AU syllabus pp. 59–60; assignments p. 5; mid-sems pp. 9–10. Interpretive rules are predominantly judge-made; statutory entries supply context, not a fictitious universal interpretation code. Historical English cases are identified; case summaries are supplementary revision notes.')
i.sections('Constitution of India','''
a13|Article 13|Laws inconsistent with fundamental rights|Constitutional invalidity to extent of inconsistency, subject to constitutional doctrine.
a14|Article 14|Equality|Equality before law and equal protection; non-arbitrariness.
a20|Article 20(1)|Ex post facto penal law|No conviction for act not an offence when done or greater penalty than then applicable.
a21|Article 21|Life and liberty|Deprivation only by procedure established by law, interpreted as fair, just and reasonable.
a32|Articles 32, 226|Constitutional remedies|Supreme Court and High Court writ jurisdiction; ordinary statutory ouster cannot remove basic constitutional review.
a37|Article 37|Directive Principles|Not judicially enforceable but fundamental in governance and relevant to interpretation.
a141|Article 141|Binding precedent|Law declared by Supreme Court binds all courts in India.
a142|Article 142|Complete justice|Supreme Court may pass orders necessary for complete justice within constitutional bounds.
a143|Article 143|Advisory jurisdiction|President may refer questions of law or fact to Supreme Court for opinion.
a245|Article 245|Territorial extent|Parliament and State legislative territorial powers; parliamentary laws not invalid solely for extraterritorial operation.
a246|Article 246 and Seventh Schedule|Legislative competence|Distribution of legislative subjects among Union, State and Concurrent Lists.
a248|Article 248 and Entry 97 List I|Residuary power|Parliament has residuary legislative power subject to constitutional provisions.
a254|Article 254|Repugnancy|Conflict of competent Union and State laws on Concurrent matters; presidential assent exception and Parliamentary override.
a265|Article 265|Tax by authority of law|No tax levied or collected except by authority of law.
a368|Article 368|Amending power|Constitutional amendment procedure subject to basic structure limitation.
a51|Article 51(c)|International law|Directive to foster respect for international law and treaty obligations.''')
i.sections('General Clauses Act, 1897','''
g3|Section 3|General definitions|Default statutory definitions unless repugnant to subject or context.
g6|Section 6|Effect of repeal|Unless contrary intention, repeal preserves prior operation, accrued rights/liabilities and relevant proceedings.
g8|Section 8|References to repealed enactments|References ordinarily read as references to re-enacted provisions unless different intention.
g9|Section 9|Commencement and termination of time|From generally excludes first day; to generally includes last day.
g10|Section 10|Computation of time|Where court or office closed on last day, act may generally be done next open day, subject to statutory exception.
g13|Section 13|Gender and number|Masculine includes feminine and singular/plural include each other unless context contrary.
g21|Section 21|Power to issue includes amend or rescind|Power to issue notifications, orders, rules or bye-laws includes power to add, amend, vary or rescind in like manner and conditions.
g24|Section 24|Continuance of subordinate instruments|On repeal and re-enactment, compatible subordinate instruments ordinarily continue until superseded.''')
i.sections('Code of Civil Procedure, 1908','''
c9|Section 9|Civil court jurisdiction|Civil courts try civil suits unless cognisance expressly or impliedly barred.''')
i.sections('Bharatiya Nyaya Sanhita, 2023','''
b4|Section 4|Punishments|Statutory punishments include death, life imprisonment, imprisonment, forfeiture, fine and community service.
b14|Sections 14–44|General exceptions|Criminal liability subject to statutory general exceptions, including private defence.''')
i.cases('''
sussex|Sussex Peerage Case|1844|UK||Interpretation of statutory marriage requirements was disputed.|The House of Lords emphasised the ordinary meaning of clear words.|Where statutory words are plain, apply their ordinary grammatical meaning.
 kanai|Kanai Lal Sur v. Paramnidhi Sadhukhan|1957|SC||Statutory provisions relating to tenancy and eviction were disputed.|The Court stressed the primacy of the enacted language.|If words are clear, courts cannot substitute a hypothetical legislative intention.
 keshavji|Keshavji Ravji & Co. v. CIT|1990|SC|a265|Tax deductions under a statutory provision were disputed.|The Court interpreted the enacted words in their context rather than imposing an assumed policy.|Legislative intention is primarily gathered from statutory language read in context.
 rbi|Reserve Bank of India v. Peerless General Finance and Investment Co.|1987|SC||A savings scheme was examined under regulatory legislation.|The Court interpreted provisions against the statute's scheme and purpose.|Text and context are both essential; read the whole statute.
 grey|Grey v. Pearson|1857|UK||Words of a testamentary instrument produced difficulty in construction.|The Court explained the qualification to ordinary grammatical meaning.|Ordinary meaning may be modified to avoid absurdity or inconsistency within the instrument.
 adler|Adler v. George|1964|UK||A person obstructed forces inside a prohibited place; statute referred to vicinity.|The Court construed the provision to include conduct inside the place.|Avoid an absurd distinction defeating the evident statutory purpose.
 tirath|Tirath Singh v. Bachittar Singh|1955|SC||Election law notice provisions were disputed.|The Court avoided a literal reading that produced an absurd result.|Modify literal meaning where necessary to avoid absurdity and effect clear legislative intent.
 heydon|Heydon's Case|1584|UK||A dispute concerned the effect of a statute remedying abuses of ecclesiastical property leases.|The court articulated four questions for construing remedial legislation.|Identify prior law, mischief, remedy and reason; construe to suppress mischief and advance remedy.
 smith|Smith v. Hughes|1960|UK||Persons solicited from balconies or windows toward people in a street.|The Court treated the conduct as within the street-soliciting prohibition.|Interpret the prohibition in light of the mischief aimed at, not just physical location.
 bengal|Bengal Immunity Co. v. State of Bihar|1955|SC|a246|Interstate sales taxation raised constitutional interpretation issues.|The Court considered the mischief addressed by constitutional tax restrictions and overruled earlier authority.|Historical background and mischief can illuminate the purpose of constitutional provisions.
 kpv|K.P. Varghese v. ITO|1981|SC|a265|Tax authorities sought to apply deemed consideration rule without proof of understatement.|The Court construed the provision purposively to target understated consideration.|Avoid literal application defeating legislative purpose; admissible legislative materials may assist.
 workmen|Workmen of American Express International Banking Corp. v. Management|1985|SC||The computation of continuous service for labour protection was disputed.|The Court adopted a purposive reading including paid holidays as relevant days.|Beneficial labour legislation should be construed to advance its protective object.
 bshah|B. Shah v. Presiding Officer, Labour Court|1978|SC||Maternity benefit calculation excluded Sundays during the relevant period.|The Court included Sundays in the benefit period.|Social welfare legislation should receive an interpretation advancing the benefit.
 regional|Regional Director, ESIC v. Francis De Costa|1996|SC||A worker suffered an accident while travelling to work before reaching employment premises.|The Court held the required employment nexus absent on the facts.|Beneficial construction cannot eliminate express statutory requirements.
 toll|Tolaram Relumal v. State of Bombay|1954|SC|a20|Criminal liability under rent-control legislation was disputed.|The Court declined to extend penal language to the disputed conduct.|If two reasonable constructions of a penal provision remain, prefer the one avoiding penalty.
 nathulal|Nathulal v. State of M.P.|1966|SC||A dealer possessed foodgrains believing a licence would be issued.|The Court found absence of requisite guilty mind under the provision.|Mens rea ordinarily presumed unless expressly or by necessary implication excluded.
 mayor|State of Maharashtra v. Mayer Hans George|1965|SC||A passenger carried gold into India contrary to a regulatory notification.|The Court upheld conviction despite claimed lack of knowledge of notification.|Statutory purpose and language may exclude mens rea for regulatory offences.
 sherras|Sherras v. De Rutzen|1895|UK||A publican served a police officer believed to be off duty.|Conviction was set aside on the relevant statutory construction.|Presumption of mens rea may be displaced by subject matter or statutory language.
 sweet|Sweet v. Parsley|1970|UK||A landlord was unaware tenants used premises for cannabis-related activity.|Conviction was overturned.|Mens rea is presumed in criminal legislation unless Parliament clearly displaces it.
 mathuram|Mathuram Agrawal v. State of M.P.|1999|SC|a265|Municipal taxation liability was disputed under ambiguous charging provisions.|The Court required clear statutory authority for the levy.|Tax cannot be imposed by inference or intendment; essential charging elements must be clear.
 vatika|CIT v. Vatika Township Pvt. Ltd.|2015|SC|a265|A surcharge provision was sought to be applied to earlier periods.|The Constitution Bench held the provision prospective.|New burdens ordinarily operate prospectively unless contrary legislative intent is clear.
 dilip|Commissioner of Customs v. Dilip Kumar & Co.|2018|SC|a265|Importers claimed exemption under ambiguous notification.|The Constitution Bench placed burden of establishing exemption eligibility on claimant.|Ambiguity in an ordinary exemption notification generally favours revenue; distinguish charging provisions and beneficial exemptions.
 amba|Ambay Cements v. State of M.P.|2005|SC|a265|Tax exemption was sought despite failure to comply with prescribed conditions.|The Court insisted on mandatory exemption conditions.|Equity cannot replace statutory eligibility requirements for a fiscal exemption.
 venter|Venkataramana Devaru v. State of Mysore|1958|SC|a13|Denominational temple rights conflicted with constitutional temple-entry reform.|The Court reconciled competing constitutional provisions.|Harmonious construction gives effect to both provisions as far as possible.
 rajkrushna|Raj Krushna Bose v. Binod Kanungo|1954|SC||Election provisions appeared to conflict.|The Court construed them together to preserve their operation.|Avoid a construction making one statutory provision redundant or destructive of another.
 bhavnagar|Bhavnagar University v. Palitana Sugar Mill Pvt. Ltd.|2003|SC||Planning statute and lapse of land reservation were disputed.|The Court enforced statutory time consequences rather than extending language.|Read provisions harmoniously without supplying omitted legislative language.
 gramin|Grasim Industries Ltd. v. Collector of Customs|2002|SC||Classification under statutory tariff entries was disputed.|The Court stressed context and giving effect to each word.|Interpret statutory language as a whole without rendering words surplusage.
 amar|Amar Chandra Chakraborty v. Collector of Excise|1972|SC||Excise powers were challenged by invoking ejusdem generis.|The Court explained conditions for applying the doctrine.|Specific words must form a class, not exhaust it, and be followed by general words without contrary intent.
 siddeshwari|Siddeshwari Cotton Mills Pvt. Ltd. v. Union of India|1989|SC||Textile processes were classified under a phrase ending in any other process.|The Court read general words in light of specified processes.|Ejusdem generis limits general words to the genus indicated by preceding specifics where context supports it.
 rohit|Rohit Pulp & Paper Mills Ltd. v. Collector of Central Excise|1990|SC||A paper exemption notification used a list of associated categories.|The Court interpreted the disputed word in the setting of neighbouring words.|Noscitur a sociis derives meaning from associated words where ambiguity exists.
 hospital|State of Bombay v. Hospital Mazdoor Sabha|1960|SC||Hospital employees claimed industrial protections under a broadly worded definition.|The Court rejected a restrictive reading based on associated words on those facts.|Noscitur cannot defeat deliberately broad statutory language.
 padma|Padma Sundara Rao v. State of Tamil Nadu|2002|SC||Land acquisition proceedings raised a question of an omitted time-limit rule.|The Court refused to supply a casus omissus without clear necessity from the statute itself.|Courts ordinarily cannot fill legislative omissions by adding words.
 nagar|Nagar Palika Nigam v. Krishi Upaj Mandi Samiti|2008|SC||Municipal and market legislation overlapped in their operation.|The Court examined the relationship of special and general provisions.|Specific provisions ordinarily prevail over general provisions addressing the same matter when conflict cannot be reconciled.
 j k|J.K. Cotton Spinning & Weaving Mills Co. v. State of U.P.|1961|SC||General and specific provisions of an industrial order appeared inconsistent.|The Court gave effect to the specific provision in its field.|Generalia specialibus non derogant: special provisions govern their specific subject over general provisions.
 naz|Nazir Ahmad v. King Emperor|1936|PC||A confession was sought to be proved despite non-compliance with prescribed recording procedure.|The Board required adherence to statutory procedure.|Where statute prescribes a manner of doing a thing, ordinarily do it in that manner or not at all.
 bhikraj|Bhikraj Jaipuria v. Union of India|1962|SC||Government contracts did not comply with prescribed constitutional formalities.|The Court treated the requirements as mandatory.|Mandatory formalities protect public interests; non-compliance has statutory consequences.
 khub|State of U.P. v. Manbodhan Lal Srivastava|1957|SC||Disciplinary action was challenged for lack of consultation with Public Service Commission.|The Court held consultation requirement directory in the relevant sense.|Use purpose, context and consequences rather than shall alone to decide mandatory or directory character.
 sharif|Sharif-ud-Din v. Abdul Gani Lone|1980|SC||Election petition procedural compliance was disputed.|The Court assessed whether non-compliance defeated legislative purpose.|Mandatory/directory distinction turns on purpose, language and consequences of breach.
 sangram|Sangram Singh v. Election Tribunal, Kotah|1955|SC||Procedural rules governing participation in election proceedings were disputed.|The Court construed procedure to advance fair adjudication.|Procedural law is designed to facilitate justice, not punish parties mechanically.
 dhulabhai|Dhulabhai v. State of M.P.|1968|SC|c9|Taxpayers sought civil relief despite special statutory remedies.|The Court set out principles on exclusion of civil jurisdiction.|Ouster is not readily inferred; examine finality, adequate remedies and statutory compliance.
 secretary|Secretary of State v. Mask & Co.|1940|PC|c9|Customs proceedings were challenged by civil suit.|The Board considered the effect of statutory finality.|Exclusion of civil jurisdiction is not readily inferred, and fundamental procedural violations matter.
 lchandra|L. Chandra Kumar v. Union of India|1997|SC|a32|Constitutional tribunal provisions sought to exclude ordinary High Court review.|Court preserved High Court and Supreme Court constitutional review.|Judicial review under Articles 226/227 and 32 is basic structure.
 garikapati|Garikapati Veeraya v. N. Subbiah Choudhry|1957|SC|g6|A change in appellate jurisdiction affected litigation already instituted.|Court recognised vested right of appeal subject to express or necessary retrospective change.|Substantive vested rights ordinarily survive unless clearly taken away.
 mohar|State of Punjab v. Mohar Singh|1955|SC|g6|Repeal and replacement of an ordinance raised survival of prosecution.|Court applied repeal savings unless contrary intention appeared.|Section 6 applies to repeal with re-enactment unless new law indicates contrary intention.
 zaver|Municipal Council, Palai v. T.J. Joseph|1963|SC|g6|Two enactments with overlapping provisions raised alleged implied repeal.|Court resisted repeal absent irreconcilable inconsistency.|Implied repeal is disfavoured; reconcile statutes wherever possible.
 desh|Desh Bandhu Gupta & Co. v. Delhi Stock Exchange Association|1979|SC||Interpretation of provisions governing stock exchange arrangements was disputed.|Court considered contemporaneous administrative understanding as an aid.|Contemporanea expositio is persuasive, not controlling against clear statutory text.
 aswini|Aswini Kumar Ghose v. Arabinda Bose|1952|SC||Advocates' statutory right to practise was disputed.|Court considered statute's wording, preamble and context.|Preamble and marginal material have limited use; clear operative text prevails.
 pepper|Pepper v. Hart|1993|UK||Tax treatment of teachers' concessionary fees depended on ambiguous legislation.|House of Lords permitted limited resort to clear ministerial statements.|Legislative history may assist where statutory meaning is ambiguous or absurd under applicable conditions.
 kesavananda|Kesavananda Bharati v. State of Kerala|1973|SC|a368,a37|Constitutional amendments affecting rights and amending power were challenged.|Court held Parliament's power broad but subject to basic structure.|Constitution cannot be amended to destroy its basic structure.
 minerva|Minerva Mills Ltd. v. Union of India|1980|SC|a368,a37|Amendments expanding Article 31C and excluding amendment review were challenged.|Court invalidated relevant amendments.|Limited amending power and harmony between fundamental rights and Directive Principles form basic structure.
 burah|Queen v. Burah|1878|PC||Legislature empowered executive to extend a statute to designated areas.|Board upheld conditional legislation within legislative competence.|Competent legislature may leave conditional application to another authority without surrendering its legislative function.
 prafulla|Prafulla Kumar Mukherjee v. Bank of Commerce, Khulna|1947|PC|a246|Provincial money-lending legislation incidentally affected promissory notes.|Board upheld it as within provincial competence in substance.|Determine true nature and character; incidental encroachment does not necessarily invalidate law.
 bombay|State of Bombay v. F.N. Balsara|1951|SC|a246|Prohibition legislation was challenged on distribution of legislative powers.|Court examined pith and substance and severability.|Legislative competence turns on true subject, not incidental effect.
 dhillon|Union of India v. H.S. Dhillon|1972|SC|a248|Parliamentary wealth tax including agricultural land was challenged.|Court upheld Parliamentary competence under residuary power.|If matter not within State List, examine Parliament's residuary competence.
 karunanidhi|M. Karunanidhi v. Union of India|1979|SC|a254|State law concerning misconduct was challenged as repugnant to Central criminal law.|Court found no necessary irreconcilable conflict on the relevant comparison.|Repugnancy requires genuine conflict, intended exhaustive occupation or inability to obey both laws.
 tika|Tika Ramji v. State of U.P.|1956|SC|a254|State sugarcane regulation was challenged as conflicting with Central law.|Court distinguished fields covered by the enactments.|Occupied field requires actual coverage of the relevant subject; overlap alone insufficient.
 golak|I.C. Golak Nath v. State of Punjab|1967|SC|a141,a368|Constitutional amendments affecting fundamental rights were challenged.|Court adopted prospective overruling while restricting amendment power, later superseded by Kesavananda.|Prospective overruling may protect past transactions while changing precedent for future; distinguish later constitutional law.
 antulay|A.R. Antulay v. R.S. Nayak|1988|SC|a141,a142|Earlier Supreme Court direction transferred trial to a forum depriving statutory safeguards.|Court corrected its prior direction.|Court can correct its own erroneous order that violates law and rights; distinguish precedent from case-specific correction.
 central|Central Board of Dawoodi Bohra Community v. State of Maharashtra|2005|SC|a141|A question arose about the authority of benches of different strengths.|Court restated bench-strength rules.|Smaller benches are bound by larger benches; doubt should be referred to an appropriate larger bench.
 bengalschool|Bengal Immunity Co. v. State of Bihar|1955|SC|a141|The Supreme Court reconsidered its earlier interstate sales tax precedent.|Court recognised power to depart from its prior decisions in appropriate cases.|Stare decisis does not make Supreme Court precedent permanently immutable.
 maneka|Maneka Gandhi v. Union of India|1978|SC|a14,a21|Passport was impounded without prior disclosure of reasons.|Court read Articles 14, 19 and 21 together and required fair procedure.|Constitutional rights are interconnected and interpreted to protect substantive fairness.
 vishaka|Vishaka v. State of Rajasthan|1997|SC|a51,a14,a21|Absence of workplace sexual harassment legislation prompted public interest proceedings.|Court framed binding guidelines using constitutional rights and compatible international norms until legislation.|International norms consistent with domestic rights can inform constitutional interpretation in a legislative gap.
 jolly|Jolly George Varghese v. Bank of Cochin|1980|SC|a51|Civil imprisonment for debt was challenged with reference to international covenant.|Court construed domestic law consistently with human rights so far as possible.|International treaties do not automatically override domestic law; interpret compatibly where possible.
 gvk|GVK Industries Ltd. v. ITO|2011|SC|a245|Parliamentary power over extra-territorial aspects was disputed.|Court explained constitutional requirement of connection with India.|Parliament may legislate for extra-territorial aspects having relevant nexus with India.
 asif|Asif Hameed v. State of J&K|1989|SC||Judicial directions concerning medical college admissions raised separation of powers.|Court emphasised constitutional boundaries of institutional roles.|Judiciary reviews legality but should not assume executive or legislative functions.
 divmanager|Divisional Manager, Aravali Golf Club v. Chander Haas|2008|SC||Court directions effectively created posts for employees.|Supreme Court cautioned against judicial intrusion into policy choices.|Judicial restraint requires respecting institutional competence and statutory limits.
 rattan|Rattan Lal v. State of Punjab|1965|SC|a20|A young offender sought benefit of probation legislation enacted after offence.|Court applied beneficial reform in the pending matter.|Article 20(1) prohibits harsher retrospective punishment, not beneficial mitigation where law permits.
 mithu|Mithu v. State of Punjab|1983|SC|a14,a21|Mandatory death penalty for murder by a life convict under former IPC section 303 was challenged.|Court struck down the mandatory provision.|Punishment provisions must permit constitutionally fair and non-arbitrary treatment.
'''.replace('\n ','\n').replace('j k|','jk|'))
# same judgment, merge precedent cross-links rather than duplicate
for x in i.d['cases']:
 if x['id']=='bengal': x['relatedSections'].append('a141'); x['foundationSections'].append('a141'); x['foundation']+='; Constitution of India Article 141 (revision link)'
i.d['cases']=[x for x in i.d['cases'] if x['id']!='bengalschool']
i.topics('''
intro|Interpretation versus construction|M|AB|Interpretation as ascertaining meaning; construction as determining legal effect where language needs application or inference; terms often overlap.|g3|kanai,rbi|padma
literal|Literal rule and primary rule|M|ABC|Ordinary grammatical meaning in context; courts do not rewrite clear law.|g3|sussex,kanai,keshavji|rbi
golden|Golden rule and avoidance of absurdity|M|ABC|Depart narrowly from literal meaning to avoid absurdity or repugnance where intent permits.|g3|grey,tirath,adler|
mischief|Mischief rule|M|ABC|Prior law, mischief, remedy, reason; suppress mischief and advance remedy.|g3|heydon,smith,bengal|kpv
purposive|Purposive interpretation and context|M|ABC|Read text in statutory scheme and object; do not replace enacted words with preference.|g3|rbi,kpv,kanai|
harmonious|Harmonious construction|M|ABC|Reconcile provisions to give effect to all and avoid collision or redundancy.|g3,a13|rajkrushna,venter,bhavnagar|gramin
beneficial|Beneficial and restrictive construction|M|ABC|Welfare statute interpreted to advance protection within permissible language.|g3|workmen,bshah,regional|
penal|Strict construction of penal statutes|M|ABC|No penal liability by strained implication; resolve genuine ambiguity appropriately.|a20,b14|toll,nathulal,sweet|mayor
mensrea|Mens rea in statutory offences|M|ABC|Presumption of guilty mind unless language, purpose or necessary implication excludes it.|b14|nathulal,mayor,sherras|sweet
fiscal|Fiscal statutes and exemptions|M|ABC|Charging provisions require clear authority; distinguish exemption eligibility and purposive reading.|a265|mathuram,dilip,kpv|amba
internal|Internal aids to interpretation|M|AB|Title, preamble, definitions, headings, provisos, explanations, schedules and punctuation.|g3|aswini,rbi,gramin|
external|External aids to interpretation|M|AB|Historical context, legislative history, reports, dictionaries, prior law and international instruments.|a51|kpv,pepper,desh|vishaka
ejusdem|Ejusdem generis|M|ABC|General words following specific words may be restricted to their identifiable genus.|g3|amar,siddeshwari|
noscitur|Noscitur a sociis|M|ABC|Meaning of ambiguous word informed by associated words; not a rigid rule.|g3|rohit,hospital|
special|Generalia specialibus non derogant|I|ABC|Special provisions normally prevail in their field over irreconcilable general provisions.|g3|jk,nagar|
mandatory|Mandatory and directory provisions|M|ABC|Determine legislative intent using wording, purpose, consequences and statutory scheme.|g9,g10|sharif,khub,naz|bhikraj
waiver|Absolute and qualified duties, waiver and impossibility|I|ABC|Public-interest mandatory duties generally cannot be waived; impossibility and procedural consequences depend on statute.|g10|naz,bhikraj,sangram|
casus|Casus omissus and exceptional construction|M|ABC|Courts cannot add omitted words except narrow necessity within statute's own scheme.|g3|padma,bhavnagar|
retrospective|Retrospective operation and accrued rights|M|ABC|Presumption against new burdens or impairment of vested rights; distinguish procedural changes and express intent.|g6,a20|vatika,garikapati,rattan|
repeal|Express and implied repeal, savings|M|ABC|Avoid implied repeal; preserve accrued rights and compatible instruments absent contrary intention.|g6,g8,g24|mohar,zaver|
commonlaw|Presumption against change in common law|I|AB|Avoid assuming displacement of established rights without statutory indication; text and purpose prevail.|g6|garikapati,padma|
jurisdiction|Presumptions concerning jurisdiction|M|ABC|Civil jurisdiction presumed unless excluded; distinguish constitutional review and new statutory jurisdiction.|c9,a32|dhulabhai,secretary,lchandra|
contemporanea|Contemporanea expositio|I|A|Contemporary official understanding may assist ambiguous older provisions, not override clear words.|g3|desh|
territorial|Territorial operation, Crown and foreign rights|I|AB|Territorial competence and nexus; historical Crown presumption context-specific and not automatically applicable to India.|a245|gvk|
international|Presumption against violation of international law|I|AB|Prefer compatible interpretation where possible; treaty does not override contrary statute without legal basis.|a51|jolly,vishaka|
constitutional|Constitutional interpretation|M|AB|Broad, structural, purposive reading; constitutional supremacy, rights and competence.|a13,a21,a246|maneka,kesavananda,burah|
pith|Pith and substance|M|ABC|True nature and character determines legislative competence despite incidental encroachment.|a246|prafulla,bombay|
residuary|Residuary legislative power|I|ABC|Parliament's residual power under Article 248 and Entry 97, subject to constitutional distribution.|a248,a246|dhillon|
repugnancy|Repugnancy and occupied field|M|ABC|Concurrent legislation conflict, exhaustive coverage and Article 254 priority and exceptions.|a254,a246|karunanidhi,tika|
 amendment|Amending power and Directive Principles|M|AB|Constitutional amendments limited by basic structure; harmonise rights and directive principles.|a368,a37|kesavananda,minerva|
stare|Stare decisis and overruling|M|ABC|Binding ratio, bench strength, distinguishing, overruling and prospective overruling.|a141,a142,a143|central,antulay,golak|bengal
activism|Judicial activism and creativity|M|AB|Rights-protective interpretation and remedies in gaps, within constitutional authority.|a32,a142,a21|vishaka,maneka|antulay
restraint|Judicial restraint and juristic approaches|M|AB|Respect enacted text and institutional competence; distinguish legalism, purposivism and policy preferences.|a141,a142|asif,divmanager,padma|
legislation|Principles of legislation: civil code|I|AB|Clarity, predictability, utility, fairness, enforceability, protection of rights and coherent civil remedies.|a14,a37|sangram,rbi|
punishment|Principles of penal legislation and punishments|I|AB|Legality, proportionality, deterrence, prevention, reform and fair sentencing.|a20,a21,b4|mithu,rattan,toll|
 codifying|Codifying, consolidating and amending statutes|I|AB|Read new text and purpose; use prior law where permitted; repeal and saving provisions govern transition.|g6,g8,g24|mohar,zaver|
prevent|Construction to prevent evasion and abuse|I|ABC|Prefer construction that advances lawful purpose and does not enable evasion or advantage from wrong.|g3|kpv,heydon,tirath|
'''.replace('\n ','\n'))
i.problems('''
vehicle|No vehicles in park|Statute prohibits vehicles in park; cyclist argues only motor vehicles count.|literal|g3|kanai|Read definitions and context first. Ordinary meaning may include bicycle, but purpose and statutory definition may limit scope; do not assume every statute uses same definition.
selfdefence|Literal homicide provision and lawful defence|A statutory prohibition on causing death is invoked against a person acting in lawful self-defence.|harmonious|b14|rajkrushna|Read offence with applicable general exceptions; avoid interpretation nullifying lawful private defence. Golden rule may assist if literal wording appears absurd.
safeguards|General power and specific safeguards|Section 10 grants broad regulation power; Section 20 safeguards affected persons. Authority claims Section 10 overrides Section 20.|harmonious|g3|rajkrushna|Read powers with safeguards to preserve both. Unless clear overriding language, specific safeguards constrain exercise of general power.
time|Application filed on day 35|Provision says application shall be filed within 30 days; authority rejects day 35 filing.|mandatory|g9|sharif|Determine whether limit is mandatory and whether extension or condonation exists. Shall is relevant but not conclusive; do not invent discretion.
genus|General words after specific list|Statute regulates cars, buses, trucks and other vehicles; authority includes a wheelchair.|ejusdem|g3|amar|Identify genuine genus and purpose. If motor vehicles are class, wheelchair may fall outside absent contrary intention.
penalty|Ambiguous penal language|Two equally reasonable meanings of penal provision remain after applying context and purpose.|penal|a20|toll|Prefer construction avoiding punishment where genuine ambiguity remains; no offence by judicial extension.
tax|Tax without clear charging provision|Authority relies on policy intent despite ambiguous charging words.|fiscal|a265|mathuram|Article 265 requires law; essential charge cannot be inferred from policy. Distinguish exemption disputes.
retro|New levy applied to earlier year|Amendment creates new monetary burden and is silent on past periods.|retrospective|g6|vatika|Presume prospectivity for new burdens unless express or necessarily implied contrary intent.
tribunal|Statute excludes all court review|Special law declares tribunal decisions final and excludes High Court review.|jurisdiction|a32|lchandra|Ordinary appeal/civil jurisdiction may be limited, but constitutional judicial review remains protected.
conflict|State and Union law conflict|Competent State and Parliamentary laws on Concurrent subject impose incompatible obligations.|repugnancy|a254|karunanidhi|Determine actual conflict and coverage; Union law ordinarily prevails to extent of repugnancy, subject to Article 254(2) and later override.
''')
i.save()
