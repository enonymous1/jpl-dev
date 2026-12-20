---
title: "Windows in Europe vs. Windows in the US: What the DMA Actually Changed"
slug: windows-eea-vs-us-dma
date: 2026-12-19
summary: Same Windows codebase, two different operating systems depending on the region picked at setup. In the EEA you can uninstall Edge, Bing search, and the Microsoft Store, set a real default browser in one click, and plug third-party search and feeds into the shell. In the US you mostly cannot. Here is the side-by-side, how the region gating works under the hood, what a US user can legitimately do about it, and what it would take to get the same protections here.
tags: [windows, dma, microsoft, it-admin]
card: EEA vs US · Edge, Bing, Store · region gating explained
pinned: false
---

Windows is not one operating system anymore. It is one codebase with two
behavior profiles, and which one you get is decided by the country you pick
during setup. Set up a PC in Ireland and you can uninstall Microsoft Edge,
remove Bing from Windows Search, uninstall the Microsoft Store, and set a
third-party browser as the default for every link and file type a browser
handles, in one click. Set up the identical PC in Virginia and all of that
is locked, and some Microsoft apps will open web content in Edge no matter
what your default browser is.

The split comes from the European Union's Digital Markets Act (DMA).
Microsoft was designated a gatekeeper for Windows in September 2023, the
first compliance wave landed for the March 6, 2024 deadline, and a second
wave followed in mid-2025. I compiled the differences, checked them against
Microsoft's own announcements and documentation, and wrote up how the region
gating actually works, because the mechanism matters if you administer
machines on either side of it.

## The side-by-side

| Area | EEA (EU + Iceland, Liechtenstein, Norway) | US |
|---|---|---|
| Uninstall Edge | Yes, from Start or Settings | Locked in Settings |
| Uninstall Bing web search | Yes ("Web Search from Microsoft Bing") | Locked |
| Uninstall Microsoft Store | Yes, since August 28, 2025; Store apps keep updating | Locked |
| Uninstall Camera, Cortana, Photos | Yes | Yes, this part shipped globally |
| "Set default" browser button | Sets ftp, http, https, read, plus .htm, .html, .mht, .mhtml, .shtml, .svg, .xht, .xhtml, .xml; .pdf can go to a browser; pins to Taskbar (and Start on Windows 11) unless unchecked | Sets http, https, .htm, .html only; the rest is manual |
| Microsoft apps opening links | Bing app and Start Experiences (Widgets, Lock Screen) open web content in your default browser | Some Microsoft surfaces still force Edge |
| Edge nagging | No default-browser prompt unless you open Edge yourself (since Edge 137, May 2025); no reinstall prompts after uninstall, except Store PWAs built on Edge | Prompts and reinstall nudges remain |
| Windows Search providers | Third-party providers via MSIX, multiple at once with scoping tabs, reorderable in Settings | Bing only, no provider hook |
| Widgets Board feeds | Third-party feed providers supported | Microsoft feed only |
| Account sync consent | Explicit prompt asking whether to sync Microsoft account data across Windows and Microsoft products | Standard OOBE and backup prompts |
| Windows 10 consumer ESU | Free while signed in with a Microsoft account (recheck within 60 days), no cloud backup required; or $30 one-time with a local account | Free only with Windows Backup settings sync or 1,000 Rewards points; otherwise $30 |

A few notes on that table. The Store change is the newest of the big ones:
Microsoft announced it June 2, 2025 and started rolling it out to retail
Windows 10 and 11 PCs in the EEA on August 28, 2025. Apps installed from
the Store keep receiving updates after the Store itself is removed, and the
Store can be reinstalled. The expanded default-browser handling rolled out
to retail in July 2025 (Windows 10 does not get Pin to Start, a Live Tiles
layout limitation). Multi-provider Search and the default-browser link
routing arrived in June 2025.

The ESU row needs care, because two different changes get conflated. The
consumer Windows 10 Extended Security Updates program now runs to October
12, 2027 for everyone; Microsoft extended that end date in June 2026, a
year past the original October 2026. What differs by region is how you get
it free. In the EEA, following consumer-group pressure in September 2025,
free ESU only requires staying signed in with a Microsoft account, checked
at least once every 60 days, with no Windows Backup sync required. In the
US, free still means turning on settings sync through Windows Backup or
redeeming 1,000 Microsoft Rewards points. Either way, a local-account user
can pay $30 once. Switzerland is treated with the EEA group for these
purposes, which is also true of the DMA region list in Microsoft's
compliance report, even though Switzerland is not in the EEA.

## How the gating works

Microsoft's official position is simple: Windows uses the region chosen
during device setup to decide whether the PC is in the EEA, and that
choice can only be changed by resetting the PC. Changing your region in
Settings afterward changes formats and local content, not DMA status.

Under the hood, independent analysis (Rafael Rivera documented this in
November 2023, and it has held up since) shows the check is local. A
component in `SystemSettings.DataModel.dll` reads a cached geographic
identifier, the `DeviceRegion` DWORD under
`HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Control Panel`. If that
value is missing, it falls back to the Win32 `GetUserGeoID` API and caches
the result. The numeric ID resolves to a two-letter ISO country code, and
that code is matched against
`C:\Windows\System32\IntegratedServicesRegionPolicySet.json`, a policy file
of feature entries, each with a default state and a list of region codes
where the feature is enabled. Edge uninstallability is one entry; widget
data-sharing restrictions, feed behavior, and the sign-in consent prompts
are others.

```mermaid
flowchart LR
    A[Region picked at setup] --> B[DeviceRegion registry value]
    B --> C[SystemSettings.DataModel.dll]
    C --> D{Matches EEA list in<br/>IntegratedServicesRegionPolicySet.json?}
    D -->|Yes| E[DMA behavior: uninstallable Edge,<br/>Bing, Store; provider hooks]
    D -->|No| F[Baseline behavior:<br/>locked apps, Bing-only Search]
```

Two protections keep that arrangement from being a one-line registry edit,
though neither is documented by Microsoft in any detail. The first is the
UserChoice Protection Driver, `UCPD.sys`, which arrived silently in
February and March 2024 updates. Researcher analysis shows it blocks
third-party tools from rewriting the UserChoice registry keys for http,
https, and .pdf defaults, several taskbar feed keys, and the DeviceRegion
value itself. Whatever you think of the DMA split, UCPD is also the thing
stopping malware and pushy installers from hijacking your browser default,
which is a real protection to give up. The second is servicing integrity:
community reports describe edited copies of the policy JSON causing
`sfc /scannow` failures and Windows Update errors, and cumulative updates
overwrite manual edits anyway. Microsoft has not officially documented a
hash check, so treat that as reported behavior, not a spec.

## The interoperability hooks nobody uses

The DMA also forced two extension points into the shell, and they are the
most interesting part for developers.

Windows Search web search providers are MSIX packages that declare an app
extension named `com.microsoft.windows.websearchprovider` and point at two
HTTPS endpoints: one returning JSON suggestions, one returning HTML for
the preview pane. The Search client sends a CORS preflight before each
request, so the endpoints have to answer OPTIONS correctly, which tells you
this was designed for real search engines, not local tools. Providers
auto-enable on install, results from multiple providers render side by
side, and users can reorder or disable them in Settings.

Widgets Board feed providers implement `IFeedProvider`, an out-of-process
COM interface in the Windows App SDK, with lifecycle callbacks and
optional analytics, error, and message interfaces.

Adoption has been close to zero. Google and DuckDuckGo have not shipped
official Search provider apps, and the Google-in-Start integrations in
circulation are unofficial wrappers that only work on EEA machines. The
economics are not hard to see: building and maintaining a Windows package
that only functions in one region, for a search box most users ignore, is
a hard sell inside a large company. Microsoft Learn does confirm that
enabling Developer Mode and sideloading a provider MSIX makes it appear in
the provider list for testing, but the documentation does not promise
that works on a non-EEA device without touching the region gating.

## What a US user can and cannot do

Supported, no caveats:

- Pick an EEA country during a clean install or factory reset. That is
  Microsoft's own mechanism, and you can set language, formats, and region
  preferences back afterward while keeping DMA behavior. The cost is a
  reinstall, which is exactly the friction Microsoft intended.
- Use the new global Search toggles. Starting with the August 2026
  optional update KB5120998 (builds 26100.9278 and 26200.9278), Microsoft
  began a gradual rollout of Settings toggles under Privacy & security,
  then Search, to hide web results and Microsoft Store suggestions. This
  is real spillover from the DMA work, and it is the first piece of it US
  users get by default. Gradual rollout means installing the update does
  not guarantee the toggles appear; they arrive when Microsoft flips the
  switch for your device.
- The older registry and policy routes to disable web suggestions still
  exist on editions that support them.

Unofficial, with risks stated plainly:

- Editing `IntegratedServicesRegionPolicySet.json` to add your country
  code, by hand or with a tweaker app. You are modifying a protected
  system file; reported consequences include servicing failures and
  Windows Update errors, and updates revert the edit.
- Changing DeviceRegion after disabling UCPD. This works until an update
  re-enables the driver, and while it is off you have removed the
  anti-hijacking protection for your browser and PDF defaults.
- Replacing the policy DLL. Proof-of-concept territory, not something to
  run on a machine you service.

My take as someone who administers Windows: if the EEA behavior matters to
you, do the clean install with an EEA setup region and be done. It is
supported, it survives updates, and it does not require disabling a
security driver. The registry and JSON hacks are fine to understand and
fine to test in a VM. They are not a configuration I would hand to a user.

## What has spilled over globally, and what has not

The pattern so far is that Microsoft generalizes the cheap, popular parts
and keeps the unbundling regional. System Components listing and
uninstallable Camera, Cortana, and Photos shipped broadly in the first
wave. The Search web-results toggle is the big 2026 spillover. Still
EEA-only as of December 2026: uninstalling Edge, Bing web search, and the
Store; one-click default browser for all link and file types; multi-provider
Search; third-party Widgets feeds; and free ESU without cloud backup.

Other jurisdictions are moving, but none has forced a second Windows fork
yet. The one to watch is the UK. The Competition and Markets Authority
opened a strategic market status investigation into Microsoft's business
software ecosystem on May 14, 2026, published a proposed designation on
October 16, 2026, and published consultation responses on December 2,
2026. The statutory deadline for the final decision is February 13, 2027.
Designation alone sets no rules; conduct requirements would come after,
so even a yes in February means no mandated Windows changes before
mid-2027 at the earliest. Brazil is further back: its digital markets
bill passed the House on December 3, 2026 and the Senate on December 16,
2026, and awaits presidential assent, with designations and obligations
still separate proceedings after that. Japan's mobile competition law
targets phone platforms, not desktop Windows.

## What it would take to get the same protections in the US

None of the EEA behavior requires new technology. It requires a rule, a
contract, or a decision. There are five levers that could produce it on
this side of the Atlantic, and they are not equally likely.

**1. Federal legislation modeled on the DMA.** This is the only lever
that reproduces the whole table at once: designation of the largest
platforms, then duties that apply because of size rather than because a
court found a specific violation. A US version aimed at Windows would
need to say, in so many words, that a covered operating system must let
users uninstall preinstalled first-party apps, set defaults for all link
and file types a category of app handles in one action, honor that
default in first-party apps, and offer documented interoperability hooks
for search and feed providers. Two live bills cover parts of that
ground. The American Innovation and Choice Online Act (S. 4746,
introduced June 10, 2026) would ban self-preferencing and default
lock-in by platforms above a revenue and reach threshold, enforced by
the FTC, the Justice Department, and state attorneys general. The Open
App Markets Act (S. 2153, introduced June 24, 2025) targets app-store
gatekeeping. As of December 2026 both sit in the Senate Judiciary
Committee with no markup, which is also where earlier versions died:
the 2022 AICOA cleared committee and never got a floor vote. Neither
bill, as written, contains an explicit "Edge must be uninstallable"
duty. That specificity is what made the DMA effective, and it is what a
US bill would need to copy.

**2. FTC enforcement under existing law.** Section 5 of the FTC Act bans
unfair methods of competition and unfair or deceptive acts, and the
Commission can bring cases one at a time: dark-pattern default prompts
and reinstall nagging are the kind of conduct that fits a deception or
unfairness theory. What the FTC almost certainly cannot do is write a
DMA by rule. Its 2024 noncompete rule, built on the same Section 5
theory, was vacated nationwide in Ryan, LLC v. FTC on the ground that
Section 6(g) authorizes procedural rules, not substantive competition
regulation, and in September 2025 the Commission dropped its appeals
and accepted the vacatur. The Supreme Court's AMG Capital decision in
2021 also ended the FTC's use of Section 13(b) for monetary relief.
Case-by-case enforcement can punish a specific nag screen. It cannot
create a standing right to uninstall the Store.

**3. State law.** States have been the working legislature for consumer
technology rights while Congress stalls. Right-to-repair is the proof:
by the start of 2026, electronics repair laws were in force in states
covering about a quarter of the US population, with Connecticut and
Texas laws taking effect during 2026, per PIRG's tracking. A state
could write the same kind of statute for software: preinstalled apps on
a covered OS must be uninstallable, defaults must be honored, security
updates cannot be conditioned on cloud sync. State attorneys general
also enforce general consumer-protection statutes against deceptive
design today. The limits are real: a patchwork of state rules invites a
dormant Commerce Clause challenge, and Microsoft could comply state by
state, which is exactly the region-flag architecture it already built.
That last point cuts both ways. The flag exists, so state compliance
is cheap to implement, which removes the usual "technically infeasible"
defense.

**4. Procurement conditions.** Governments buy a lot of Windows.
Federal agencies, states, school districts, and large enterprises can
write EEA behavior into purchase contracts and enterprise agreements:
uninstallable first-party apps, no forced-Edge link routing, no
reinstall prompts, security updates without account sync. No statute is
required, only a contracting officer willing to specify it, and
Microsoft already ships the compliant configuration. This protects
government and enterprise fleets first, not home users, but procurement
specs have a way of becoming default expectations, and a federal
requirement would be hard to wall off from the consumer build forever.

**5. Microsoft choosing to ship it.** This is the cheapest lever and,
for the popular parts, the one already moving. The EEA code exists
behind a region list in a JSON file. Flipping the US to DMA behavior is
a policy decision, not an engineering project. The global Search toggle
shows Microsoft will generalize a DMA feature when user pressure and
competitive optics line up. What has not moved is the unbundling core,
because uninstallable Edge and Bing cost Microsoft default-browser share
and search revenue in its largest market. Voluntary action gets you the
toggles. It has not, in three years, gotten anyone an uninstall button.

My ranking, as an admin rather than a lawyer: procurement conditions
are achievable now and would help the fleets I touch; state software
rights are plausible within a few years given the repair precedent;
federal DMA-style legislation is the complete answer and the least
likely in this Congress; FTC rulemaking is a dead end after Ryan; and
voluntary spillover will keep arriving one toggle at a time. If you
want the whole table, somebody with authority has to make Microsoft
ship it, which is the entire lesson of the EEA column.

So the honest summary for a US reader: Europe got a measurably better
Windows because a regulator made Microsoft ship it, the gating is a
registry value and a JSON file guarded by a kernel driver, and the only
supported way to get that Windows in the US is to tell setup you live
somewhere you do not. The Search toggle arriving globally suggests the
wall leaks where the feature is popular enough. Edge uninstallability is
where I would watch next.

## Sources

- Microsoft, [Previewing changes in Windows to comply with the Digital Markets Act in the European Economic Area](https://blogs.windows.com/windows-insider/2023/11/16/previewing-changes-in-windows-to-comply-with-the-digital-markets-act-in-the-european-economic-area/) (November 2023, updated February 2024)
- Microsoft, [Updates to Windows for the Digital Markets Act](https://blogs.windows.com/windows-insider/2025/06/02/updates-to-windows-for-the-digital-markets-act/) (June 2, 2025, with July and August 2025 rollout updates)
- Microsoft, DMA compliance report annex for Windows (region list and setup-region mechanism)
- Rafael Rivera, [Device Region and Integrated Services Region Policy in Windows](https://www.withinrafael.com/2023/11/17/device-region-and-integrated-services-region-policy-in-windows/) (November 2023)
- UK CMA, [Microsoft's business software ecosystem](https://www.gov.uk/cma-cases/microsofts-business-software-ecosystem) (case page, updated December 2, 2026)
- Brazil Bill No. 4,675/2025 coverage: House approval December 3, 2026; Senate approval December 16, 2026
- American Innovation and Choice Online Act, [S. 4746, 119th Congress](https://www.govinfo.gov/content/pkg/BILLS-119s4746is/html/BILLS-119s4746is.htm) (introduced June 10, 2026, referred to Senate Judiciary, no markup as of December 2026)
- Open App Markets Act, [S. 2153, 119th Congress](https://www.congress.gov/bill/119th-congress/senate-bill/2153/text) (introduced June 24, 2025, referred to Senate Judiciary, no markup as of December 2026)
- FTC, [statement on Ryan, LLC v. FTC](https://www.ftc.gov/system/files/ftc_gov/pdf/ferguson-holyoak-statement-re-noncompete-acceding-vacatur.pdf) (September 5, 2025, acceding to vacatur of the Noncompete Rule); AMG Capital Management v. FTC, 2021
- PIRG, [right-to-repair coverage by state](https://pirg.org/articles/more-than-one-quarter-of-americans-covered-by-right-to-repair-come-jan-1/) (December 2025)
- Windows 10 consumer ESU terms, Microsoft US and EEA pages, checked December 2026; KB5120998 Search toggle reporting, August to November 2026
