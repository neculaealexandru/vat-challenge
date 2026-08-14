# VAT Identifier Discovery

## Part 1: Research

### Getting a sample

I started with the Companies House Free Company Data Product - the free
monthly CSV dump of every live UK company. First problem: just loading
it with `pandas.read_csv()` crashed with an out-of-memory error, the
file has 5M+ rows.The full Companies House dataset used during development is not included in the repository due to its size.The analysis can be reproduced using the provided sample dataset.

I almost made a dumber mistake before that though. Companies House also
gives you the same data split into 7 separate files, and I nearly just
grabbed the first one to save time. Turns out those are split
alphabetically by company name, so "part 1" is basically all companies
starting with A/B/C. If I'd sampled from that I'd have had a fake
"random" sample that's actually biased toward early letters of the
alphabet. Fixed both problems at once by reading the full file in
chunks (200k rows at a time) and grabbing a few random rows from each
chunk. Ended up with 435 companies, spread across the whole register.

### Source 1: company's own website

Idea: some UK companies have to show their VAT number by law (invoices,
terms & conditions pages), so maybe I can just... find it there.

I went through a chunk of the sample by hand - googled the company,
checked their site's footer/T&Cs/contact page for anything that looked
like a VAT number, and every single number I found I plugged into
gov.uk's VAT checker myself to confirm it was real and matched the
company name/address. Didn't count anything unless I saw the HMRC
confirmation with my own eyes.

Out of 40 companies checked, 5 had a findable + verified VAT number.
12.5%.

| Company | VAT | HMRC confirmed? |
|---|---|---|
| 21 Six Limited | GB222270157 | yes |
| Dual Pumps Ltd | GB183107227 | yes |
| WD Plastering and Rendering Ltd | GB192411127 | yes |
| Altus Consultants Limited | GB430869876 | yes |
| Avonglen Limited | GB822580929 | yes |

12.5% isn't great on its own, but the real question is whether the
other 87.5% actually don't have a VAT number, or whether I just didn't
find it. So I pulled the `Accounts.AccountCategory` field (from the
Companies House CSV) for the 35 "not found" companies to see what kind
of firms they are:

| Category | # of companies |
|---|---|
| NO ACCOUNTS FILED | 13 |
| MICRO ENTITY | 8 |
| TOTAL EXEMPTION FULL | 7 |
| DORMANT | 4 |
| AUDIT EXEMPTION SUBSIDIARY | 1 |
| FULL | 1 |
| UNAUDITED ABRIDGED | 1 |

33 out of 35 are in categories that basically scream "small/dormant/
below the VAT threshold" - so for those, "not found" probably really
does mean "doesn't have one," not "I failed." Only 2 (FULL and AUDIT
EXEMPTION SUBSIDIARY) looked like they could actually be a real
"company has one but I missed it" case, so I dug into those two
specifically for source 2 below.

### Source 2: Companies House filed accounts

Idea: small companies sometimes put extra detail in the notes to their
accounts, maybe VAT number is one of them.

Used the Companies House REST API for this (it's free and registration
is instant - worth noting because HMRC's own VAT-checking API requires
an application process that takes something like 2 weeks, which is a
non-starter for a 5-day task). Pulled the filing history for two
companies and downloaded the most recent accounts document for each:

- 21 Six Limited (08739174) - I already know this one has a VAT number
  (found it in source 1), so it's a good test case. Small company
  accounts, total-exemption-full.
- 5 Merchant Square Tenant Limited (10927715) - one of the 2 "maybe I
  missed it" cases from source 1. Fuller accounts, 22 pages, full
  balance sheet.

Result: nothing, on both. No VAT number anywhere in either document.

The important bit here is that I already knew 21 Six Limited *has* a
VAT number, so this isn't "small companies don't have VAT" - it's that
VAT registration number just isn't a field the UK accounting standards
(FRS 101/102) require you to disclose, no matter how detailed your
accounts are. I checked this on a small-company-exemption filing and a
bigger subsidiary filing and got the same non-result both times, so I'm
fairly confident this source is just a dead end for this purpose.

One annoying detail: some of these documents only come as PDF, no
XHTML version, so if you wanted to automate reading them you'd need to
handle both formats.

### Source 3: public procurement (Contracts Finder)

Idea: companies that won government contracts might have VAT exposed
somewhere in the contract data.

Contracts Finder has a free API, no key needed. Searched for "21 Six
Limited."

Two problems immediately:
1. The search doesn't actually match on supplier name properly - it
   searches the whole notice text, so my search for "21 Six Limited"
   returned a contract where the actual supplier was a totally
   different company.
2. Even ignoring that, the `parties` section of the data (where company
   info lives) only has a `legalName` field. No VAT, no Companies House
   number, nothing like that.

Also worth saying upfront: even if this worked, it would only ever
cover the small slice of companies that have won a government contract
- most of my sample never would, so this source has a coverage ceiling
regardless.

### Trying to automate the search (and finding a genuinely bad bug)

Manual searching obviously doesn't scale, so I wrote a script:
DuckDuckGo search for `"{company name} {town} official website"`,
filter out obvious junk domains (Wikipedia, Facebook, Companies House
itself, various company directory sites), grab the top result, scan the
page + linked terms/contact pages for a VAT pattern.

First test batch, no safety checks yet - and I caught something bad.
One of the companies, "AL-SUMOUD INVESTMENT UNION LTD," is registered
in Manchester. The search matched it to manutd.com. Manchester United's
website. The script pulled Manchester United's actual VAT number
(GB169175270, which IS real and valid) and would have reported it as
this random small company's VAT number.

That's the exact failure mode the task description warns about - a
wrong-but-plausible number is way worse than nothing, because it looks
correct. HMRC's checker would even confirm the number is valid, since
it genuinely is - just for the wrong company. Nothing about the pipeline
would have flagged this on its own.

So I added a check: after finding a VAT number, does the company's
registered town actually show up anywhere on the page? And I kept
extending the blocklist (manutd.com, plus recurring junk sites like
yell.com, cylex-uk.co.uk, company directory sites).

Small win in the middle of this: the script independently found the
same VAT number for Avonglen Limited that I'd found manually the day
before, town check passed too. So the extraction part clearly works
when it's pointed at the right page - the actual problem is finding the
right page.

After fixing the blocklist, I ran a clean batch of 60 more companies.
Result: 0 verified VAT numbers found. And one of the "hits" earlier in
that same batch, before I'd blocked manutd.com properly, was literally
the same Manchester United bug again on a different Manchester company
(DB11 Property Ltd) - I only noticed because the VAT number repeated.

So: manual search got 12.5%. Automated search, after all the fixes, got
0/60, and would have silently gotten a "positive" rate with wrong
answers if I hadn't caught the Manchester United thing. Kind of a
humbling result but an honest one - the bottleneck isn't reading the
VAT number off a page, it's figuring out which page is actually the
right company's page in the first place.

---

## Part 2: Proof of concept - summary

- Sample: 435 companies, randomly drawn across the full Companies House
  register (not biased by the alphabet split issue above)
- 5 verified VAT numbers found manually (12.5% of 40 checked), each
  one confirmed against HMRC's checker by hand
- False positive check: every result was checked two ways - is the VAT
  number itself valid (HMRC), AND does the name/address match the
  company I was looking for. The Manchester United bug is proof the
  first check alone isn't enough.
- Automated version on 60 more companies: 0 found, after removing the
  false-positive source. Automation doesn't just underperform manual
  search here, it can actively produce confident wrong answers if you
  don't build in the second check.

---

## Part 3: what I'd do with real resources

The actual bottleneck isn't extracting a VAT number once you've got the
right page - regex handles that fine. It's finding the right official
website for a small, low-visibility company in the first place. With
real resources I'd want to swap the DuckDuckGo search for a proper
business-lookup API - there are paid data providers that map Companies
House registration numbers to verified official domains directly,
instead of guessing off search results.

On cost: doing this by hand takes a couple minutes per company, which
is fine for spot checks but obviously doesn't scale to the full UK
register. A verified-domain API would process way more per hour, but
those APIs aren't free at volume, so before committing to this route
I'd want real pricing from a couple of vendors and compare it against
just going deeper on the filed-accounts angle instead.

What breaks first at scale:
- The Manchester United problem isn't a one-off, it'll happen to any
  small company that shares a town with something big and
  search-dominant. That's a structural issue with the approach, not a
  bug I can just patch away completely.
- VAT numbers show up in wildly different places on different sites -
  footer, T&Cs, checkout page, a PDF invoice. No consistent pattern, so
  a scraper tuned for one company's site layout will quietly miss
  others instead of erroring out.
- Rate limits, both from search engines and from hammering individual
  company websites.

What I'd monitor in production: the false positive rate specifically
(not just "how many found"), checked via periodic re-verification and
random human audits. Also anything that looks like the Manchester
United pattern - the same VAT number showing up for multiple unrelated
companies is a big red flag that should trigger an automatic review.

---

## Debate topics

**Brute-forcing the HMRC checker using the checksum:** UK VAT numbers
have a checksum, so only some 9-digit combos are even valid-looking.
Technically you could generate all checksum-valid combos and check each
one against HMRC's checker, since the checker tells you the registered
name/address for a valid number - that would basically hand you a
name-to-VAT mapping for every active UK VAT registration. I don't think
it's a good idea though. It's a free public service clearly meant for
one-off lookups, not mass automated queries, and hammering it at that
scale is probably against their terms and likely to get you blocked. It
also just feels off ethically, even if the underlying info is
technically public one record at a time.

**Keeping the dataset current:** companies register and deregister all
the time so a one-time crawl goes stale fast. I wouldn't want to
re-crawl the whole thing on some schedule - Companies House publishes
daily change data (new companies, updates, dissolutions), so I'd only
re-check companies that actually changed, plus re-verify a random
sample of existing entries periodically to catch VAT numbers that got
deregistered.

**Knowing the dataset is wrong at scale with nothing to compare
against:** this is basically what the Manchester United bug taught me -
nothing in the pipeline itself flagged it as wrong, I only caught it
because I recognized a repeated number. At scale I'd lean on: multiple
sources agreeing on the same answer (higher confidence than any one
source alone), watching for weird patterns like one VAT number
attached to a bunch of unrelated companies, and just doing ongoing
random human spot-checks instead of assuming automation is right.

**Which sources I wouldn't use in a real product:** the checksum
brute-force idea above, for the ToS/ethics reasons already mentioned.
Also anything that only passes the "is this a valid VAT number" check
without a separate name/address check - that's basically the whole
lesson from this project, that check alone isn't enough to trust a
result.