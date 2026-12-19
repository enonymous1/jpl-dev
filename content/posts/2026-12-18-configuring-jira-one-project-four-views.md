---
title: "Configuring Jira Like a Manager: One Project, Four Views"
slug: configuring-jira-one-project-four-views
date: 2026-12-18
summary: A recreated worked example of how I configure Jira at admin and manager level: one fictional office IT rollout, 15 issues, and the same dataset read as a List, a Board, a Calendar, and a Timeline, with the workflow, fields, WIP limits, JQL, and automation guardrails behind the views.
tags: [jira, agile, project-management]
card: 15 fictional issues · 4 views · 2 WIP limits hit
pinned: false
---

Most Jira screenshots show a board. A board is the least interesting part. The manager-level work is the configuration underneath it: which issue types exist, which fields are required and when, what the workflow allows, where work is allowed to pile up, and which questions each view is supposed to answer. Get those decisions right and the views mostly take care of themselves. Get them wrong and every view becomes a prettier way to be confused.

This post is a worked example of how I configure that layer, using one small project read four ways.

> **Honesty note, up front.** This is a recreated, anonymized composite example. The details are generalized to protect client confidentiality, and the project, people, ticket keys, and dates are fictionalized. The figures are drawn in this site's own styling, not screenshots of any real Jira instance. What is real is the configuration judgment: the workflow, field rules, limits, and trade-offs are how I would set this project up and run it.

## The project

The fictional project is an office IT rollout, key `HVIT`: network, devices, accounts, and a cutover day, run by a lead (me, in the example), a network tech, a support specialist, and a vendor. Four epics, 15 issues underneath them. Twelve issues are in the current sprint, running to a pilot sign-in on Mar 15 and a cutover on Mar 17. Three sit in the backlog with no due dates, on purpose. Every figure below shows this same dataset, so a key means the same issue in all four views.

## Configuration first: types, workflow, fields

**Issue types stay boring.** Epic, Story, Task, Bug. That is the whole list. The dataset splits 5 Stories, 8 Tasks, and 2 Bugs, and that ratio is a health signal by itself: if Bugs start outnumbering Stories, the project is paying interest instead of building. I do not add a type for every flavor of work ("Request", "Chore", "Investigation") because each type multiplies workflows, screens, and reporting questions. Sub-tasks exist only when one issue genuinely has parallel owners; otherwise they become a hiding place for unestimated work.

**The workflow is six statuses:** Backlog, Ready, In Progress, In Review, Blocked, Done. Two choices in there do most of the work. First, Ready is separate from Backlog. Backlog means "we might do this"; Ready means "this is understood, owned, and pullable today." Second, Blocked is a status, not a flag or a comment. A flag is easy to miss in a list. A status shows up in every view, every count, and every JQL query, which is exactly where a manager needs it.

Transitions carry the rules, so the rules do not depend on memory:

- Into **Ready**: assignee and acceptance criteria are required. No owner, no Ready.
- Into **Blocked**: a reason and an unblock owner are required, plus the date it will be chased. "Blocked" without a name and a date is just a parking lot.
- Into **In Review**: evidence is required, meaning a link, a test result, or a photo of the labeled rack, not "looks good to me."
- Into **Done**: the definition of done below has to pass. There is no transition that skips In Review for Stories and Bugs, because self-certified work is how cutover day surprises happen.

**Fields are required at the moment they become true, not at creation.** At creation I require only summary, type, and component, because a ticket filed in a hallway should take twenty seconds. Priority, assignee, and acceptance criteria become required at Ready. Due date is required only when a date is externally committed, which is why the 3 backlog issues have no dates: a fake date on uncommitted work poisons the Calendar view. Resolution and evidence are required at Done. Story points are optional and, on a project this size, I would skip them entirely and forecast from issue counts and cycle time instead.

**Components are for ownership, labels are for flags.** Components are a short governed list (here: Network, Devices, Accounts, Cutover, Support, Training) and every issue has exactly one, so reporting by component always adds up to the whole project: Devices and Accounts carry 4 issues each, Network 3, Cutover 2, Support and Training 1 each. Labels are the cross-cutting flags that do not fit that tree, like `vendor` or `pilot`, and they come from a short agreed list too. Free-form labels decay into `vendor`, `Vendor`, and `vendr` within a month.

**Priority has a reserved top.** The scale is Highest, High, Medium, Low, and Highest is reserved for an outage or a cutover failure. Nothing in this dataset is Highest, and that is correct. Six issues are High, which is already a lot for 15, and the List view below is where I would interrogate that.

**Permissions separate running the project from doing the work.** Project admin (workflow, fields, board, automation) is one role, held by the lead. Team members can create, transition, and comment. The vendor sees and transitions only the issues assigned to them. Stakeholders can comment and watch, but cannot silently reprioritize; a priority change is a conversation with the lead, recorded on the issue. That last rule sounds bureaucratic until the first time a High quietly becomes a Highest over a weekend.

## View 1: List, for triage and audit

<figure class="jira-figure">
<figcaption><strong>Figure 1, List view.</strong> All 15 fictional issues, sorted by key. The audit questions live here: who is overloaded, what has no owner, and what has no date.</figcaption>
<table class="jira-table">
<thead><tr><th scope="col">Key</th><th scope="col">Summary</th><th scope="col">Type</th><th scope="col">Status</th><th scope="col">Assignee</th><th scope="col">Priority</th><th scope="col">Due</th><th scope="col">Component</th></tr></thead>
<tbody>
<tr><th scope="row">HVIT-101</th><td>Confirm switch port map for the new office floor</td><td>Story</td><td><span class="jira-pill jira-pill--status">In Progress</span></td><td>Network</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 3</td><td>Network</td></tr>
<tr><th scope="row">HVIT-102</th><td>Label and test the desk network drops</td><td>Task</td><td><span class="jira-pill jira-pill--status">In Review</span></td><td>Network</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>Mar 4</td><td>Network</td></tr>
<tr><th scope="row">HVIT-103</th><td>Two meeting rooms have no network link</td><td>Bug</td><td><span class="jira-pill jira-pill--status">Blocked</span></td><td>Vendor</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 5</td><td>Network</td></tr>
<tr><th scope="row">HVIT-104</th><td>Image staff laptops to the standard build</td><td>Story</td><td><span class="jira-pill jira-pill--status">In Progress</span></td><td>Support</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 8</td><td>Devices</td></tr>
<tr><th scope="row">HVIT-105</th><td>Enroll laptops in device management</td><td>Task</td><td><span class="jira-pill jira-pill--status">Ready</span></td><td>Support</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>Mar 10</td><td>Devices</td></tr>
<tr><th scope="row">HVIT-106</th><td>Stage the spare laptop and charger pool</td><td>Task</td><td><span class="jira-pill jira-pill--status">Done</span></td><td>Support</td><td><span class="jira-pill jira-pill--pri-low">Low</span></td><td>Mar 4</td><td>Devices</td></tr>
<tr><th scope="row">HVIT-107</th><td>Create staff accounts from the approved roster</td><td>Story</td><td><span class="jira-pill jira-pill--status">In Progress</span></td><td>Lead</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 9</td><td>Accounts</td></tr>
<tr><th scope="row">HVIT-108</th><td>Apply group access for the shared drives</td><td>Task</td><td><span class="jira-pill jira-pill--status">Ready</span></td><td>Lead</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>Mar 11</td><td>Accounts</td></tr>
<tr><th scope="row">HVIT-109</th><td>Test sign-in with pilot users</td><td>Task</td><td><span class="jira-pill jira-pill--status">Ready</span></td><td>Lead</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 15</td><td>Accounts</td></tr>
<tr><th scope="row">HVIT-110</th><td>Draft the cutover runbook and rollback point</td><td>Story</td><td><span class="jira-pill jira-pill--status">In Progress</span></td><td>Lead</td><td><span class="jira-pill jira-pill--pri-high">High</span></td><td>Mar 12</td><td>Cutover</td></tr>
<tr><th scope="row">HVIT-111</th><td>Book movers and confirm the loading dock window</td><td>Task</td><td><span class="jira-pill jira-pill--status">Blocked</span></td><td>Vendor</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>Mar 10</td><td>Cutover</td></tr>
<tr><th scope="row">HVIT-112</th><td>Printer queue drops long print jobs</td><td>Bug</td><td><span class="jira-pill jira-pill--status">In Review</span></td><td>Support</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>Mar 5</td><td>Support</td></tr>
<tr><th scope="row">HVIT-113</th><td>Record a short desk setup video</td><td>Task</td><td><span class="jira-pill jira-pill--status">Backlog</span></td><td>Unassigned</td><td><span class="jira-pill jira-pill--pri-low">Low</span></td><td>No date</td><td>Training</td></tr>
<tr><th scope="row">HVIT-114</th><td>Publish the self-service password reset guide</td><td>Story</td><td><span class="jira-pill jira-pill--status">Backlog</span></td><td>Support</td><td><span class="jira-pill jira-pill--pri-medium">Medium</span></td><td>No date</td><td>Accounts</td></tr>
<tr><th scope="row">HVIT-115</th><td>Audit retired equipment for disposal</td><td>Task</td><td><span class="jira-pill jira-pill--status">Backlog</span></td><td>Unassigned</td><td><span class="jira-pill jira-pill--pri-low">Low</span></td><td>No date</td><td>Devices</td></tr>
</tbody>
</table>
</figure>

The List view answers: *is the data honest, and who is carrying what?* Reading this one as a manager, four things stand out. Support holds 5 of the 15 issues and the lead holds 4, so those two are the capacity risk, not the vendor. The 2 unassigned issues (HVIT-113, HVIT-115) are both Low priority backlog items, which is acceptable and deliberate; an unassigned issue anywhere else would be a defect. The 3 issues with no due date are exactly the 3 backlog issues, so the Calendar view can be trusted. And 6 High priorities out of 15 is the number I would push on in refinement: either the cutover really is that tight, or High has inflated into "normal."

This is also the bulk-edit and audit view. Reassigning a component, fixing a label, or checking that every Blocked issue has an unblock owner are List jobs, done with JQL rather than clicking through cards:

```text
project = HVIT AND status = Blocked ORDER BY priority DESC, due ASC
project = HVIT AND assignee is EMPTY AND status != Backlog
project = HVIT AND due <= 7d AND statusCategory != Done ORDER BY due ASC
```

The second query should always return zero. It is a guardrail, not a report: if it ever returns a row, something entered the sprint without an owner.

## View 2: Board, for flow and blockers

<figure class="jira-figure">
<figcaption><strong>Figure 2, Board view.</strong> The 12 sprint issues only; the 3 backlog issues stay off the board. In Progress and In Review are both at their WIP limits, so the next move is finishing, not starting.</figcaption>
<div class="jira-board">
<section class="jira-col" aria-label="Ready column, 3 issues"><h4>Ready <span class="jira-count">3</span></h4><ul><li class="jira-card"><span class="jira-card-key">HVIT-105</span> Enroll laptops in device management<span class="jira-card-meta">Support · Medium · due Mar 10</span></li><li class="jira-card"><span class="jira-card-key">HVIT-108</span> Apply group access for the shared drives<span class="jira-card-meta">Lead · Medium · due Mar 11</span></li><li class="jira-card"><span class="jira-card-key">HVIT-109</span> Test sign-in with pilot users<span class="jira-card-meta">Lead · High · due Mar 15</span></li></ul></section>
<section class="jira-col" aria-label="In Progress column, 4 issues"><h4>In Progress <span class="jira-count">4</span> <span class="jira-wip">WIP limit 4</span></h4><ul><li class="jira-card"><span class="jira-card-key">HVIT-101</span> Confirm switch port map for the new office floor<span class="jira-card-meta">Network · High · due Mar 3</span></li><li class="jira-card"><span class="jira-card-key">HVIT-104</span> Image staff laptops to the standard build<span class="jira-card-meta">Support · High · due Mar 8</span></li><li class="jira-card"><span class="jira-card-key">HVIT-107</span> Create staff accounts from the approved roster<span class="jira-card-meta">Lead · High · due Mar 9</span></li><li class="jira-card"><span class="jira-card-key">HVIT-110</span> Draft the cutover runbook and rollback point<span class="jira-card-meta">Lead · High · due Mar 12</span></li></ul></section>
<section class="jira-col" aria-label="In Review column, 2 issues"><h4>In Review <span class="jira-count">2</span> <span class="jira-wip">WIP limit 2</span></h4><ul><li class="jira-card"><span class="jira-card-key">HVIT-102</span> Label and test the desk network drops<span class="jira-card-meta">Network · Medium · due Mar 4</span></li><li class="jira-card"><span class="jira-card-key">HVIT-112</span> Printer queue drops long print jobs<span class="jira-card-meta">Support · Medium · due Mar 5</span></li></ul></section>
<section class="jira-col" aria-label="Blocked column, 2 issues"><h4>Blocked <span class="jira-count">2</span></h4><ul><li class="jira-card"><span class="jira-card-key">HVIT-103</span> Two meeting rooms have no network link<span class="jira-card-meta">Vendor · High · due Mar 5</span></li><li class="jira-card"><span class="jira-card-key">HVIT-111</span> Book movers and confirm the loading dock window<span class="jira-card-meta">Vendor · Medium · due Mar 10</span></li></ul></section>
<section class="jira-col" aria-label="Done column, 1 issues"><h4>Done <span class="jira-count">1</span></h4><ul><li class="jira-card"><span class="jira-card-key">HVIT-106</span> Stage the spare laptop and charger pool<span class="jira-card-meta">Support · Low · due Mar 4</span></li></ul></section>
</div>
</figure>

The Board answers a different question: *what is moving, what is stuck, and what should nobody start?* It shows the 12 sprint issues only. In Progress is at its WIP limit of 4 and In Review is at its limit of 2, so the correct management move is unglamorous: nobody pulls new work, the reviewers clear HVIT-102 and HVIT-112, and the lead spends the day unblocking the vendor on HVIT-103 and HVIT-111 instead of starting HVIT-109 early and feeling productive.

WIP limits are the whole point. Without them, In Progress fills with started work that makes everyone feel busy while nothing finishes, and In Review becomes a queue nobody owns. The limits here are set from team size, not aspiration: four people, so 4 in progress, and review capacity is the real bottleneck, so 2. Blocked gets its own column for the same reason it is a status. If blocked work sat inside In Progress, the column count would flatter the team's actual throughput.

Two board settings matter beyond the columns. Swimlanes by component, so a Network problem reads as a Network problem instead of three unrelated cards. And quick filters for the questions asked every morning: Blocked, Due this week, Vendor, and Mine. If a filter is not used weekly, it gets deleted; a board with fifteen saved filters has none.

## View 3: Calendar, for due-date collisions

<figure class="jira-figure">
<figcaption><strong>Figure 3, Calendar view.</strong> The 11 open sprint issues by due date. Two days carry two deadlines each, and one of those four issues is blocked, which is the collision that matters.</figcaption>
<table class="jira-table">
<thead><tr><th scope="col">Due date</th><th scope="col">Issues due</th></tr></thead>
<tbody>
<tr><th scope="row">Wed Mar 3</th><td>HVIT-101 Confirm switch port map for the new office floor <span class="jira-card-meta">(Network, In Progress, High)</span></td></tr>
<tr><th scope="row">Thu Mar 4</th><td>HVIT-102 Label and test the desk network drops <span class="jira-card-meta">(Network, In Review, Medium)</span></td></tr>
<tr><th scope="row">Fri Mar 5 <span class="jira-pill jira-pill--pri-high">2 due</span></th><td>HVIT-103 Two meeting rooms have no network link <span class="jira-card-meta">(Vendor, Blocked, High)</span><br>HVIT-112 Printer queue drops long print jobs <span class="jira-card-meta">(Support, In Review, Medium)</span></td></tr>
<tr><th scope="row">Mon Mar 8</th><td>HVIT-104 Image staff laptops to the standard build <span class="jira-card-meta">(Support, In Progress, High)</span></td></tr>
<tr><th scope="row">Tue Mar 9</th><td>HVIT-107 Create staff accounts from the approved roster <span class="jira-card-meta">(Lead, In Progress, High)</span></td></tr>
<tr><th scope="row">Wed Mar 10 <span class="jira-pill jira-pill--pri-high">2 due</span></th><td>HVIT-105 Enroll laptops in device management <span class="jira-card-meta">(Support, Ready, Medium)</span><br>HVIT-111 Book movers and confirm the loading dock window <span class="jira-card-meta">(Vendor, Blocked, Medium)</span></td></tr>
<tr><th scope="row">Thu Mar 11</th><td>HVIT-108 Apply group access for the shared drives <span class="jira-card-meta">(Lead, Ready, Medium)</span></td></tr>
<tr><th scope="row">Fri Mar 12</th><td>HVIT-110 Draft the cutover runbook and rollback point <span class="jira-card-meta">(Lead, In Progress, High)</span></td></tr>
<tr><th scope="row">Mon Mar 15</th><td>HVIT-109 Test sign-in with pilot users <span class="jira-card-meta">(Lead, Ready, High)</span></td></tr>
</tbody>
</table>
</figure>

The Calendar answers: *where do commitments collide?* It plots the 11 open sprint issues by due date. Two days carry two deadlines each. Fri Mar 5 has HVIT-103, the blocked meeting-room network bug, landing the same day as HVIT-112, the printer queue bug, both needing attention before the weekend. Wed Mar 10 has HVIT-105, laptop enrollment, due the same day as HVIT-111, the blocked movers booking. The Mar 10 pair is the dangerous one, because one of the two is blocked and the other depends on laptop imaging finishing Mar 8. A collision with a blocked issue is not a busy day; it is a forecast error waiting to be admitted.

The management response is to renegotiate the movable date before it arrives, not to discover the collision on the day. The printer bug can slide; the network bug gates the pilot. The Calendar is where that trade is visible early enough to make calmly. This view only works because of the field rule from earlier: dates mean committed dates. The moment every ticket gets a speculative due date, the Calendar fills with noise and the real collisions hide in it.

## View 4: Timeline, for dependencies and slip

<figure class="jira-figure">
<figcaption><strong>Figure 4, Timeline view.</strong> The four epics across Mar 1 to Mar 19, with the dependency that gates each one. The bar is a visual aid; the window and dependency columns carry the same information as text.</figcaption>
<table class="jira-table">
<thead><tr><th scope="col">Epic</th><th scope="col">Window</th><th scope="col">Depends on</th><th scope="col">Mar 1 to Mar 19</th></tr></thead>
<tbody>
<tr><th scope="row">Network ready</th><td>Mar 1 to Mar 5</td><td>Nothing. It starts first.</td><td class="jira-track-cell"><span class="jira-track" aria-hidden="true"><span class="jira-bar" style="left:0.0%;width:26.3%"></span></span></td></tr>
<tr><th scope="row">Devices ready</th><td>Mar 3 to Mar 10</td><td>Network drops tested (HVIT-102)</td><td class="jira-track-cell"><span class="jira-track" aria-hidden="true"><span class="jira-bar" style="left:10.5%;width:42.1%"></span></span></td></tr>
<tr><th scope="row">Accounts and access</th><td>Mar 5 to Mar 15</td><td>Approved roster; pilot after group access</td><td class="jira-track-cell"><span class="jira-track" aria-hidden="true"><span class="jira-bar" style="left:21.1%;width:57.9%"></span></span></td></tr>
<tr><th scope="row">Cutover and support</th><td>Mar 12 to Mar 19</td><td>Pilot sign-in (HVIT-109); cutover Mar 17</td><td class="jira-track-cell"><span class="jira-track" aria-hidden="true"><span class="jira-bar" style="left:57.9%;width:42.1%"></span></span></td></tr>
</tbody>
</table>
</figure>

The Timeline answers: *what gates what, and what slips when something slips?* Four epics across Mar 1 to Mar 19. Devices depend on tested network drops. Accounts run Mar 5 to Mar 15, ending in the pilot sign-in, which depends on group access being applied first. Cutover sits Mar 12 to Mar 19 with the move itself on Mar 17 and two days of hypercare after it.

The slip conversation is the valuable part. If HVIT-103, the meeting-room network bug, slips past Mar 5, the Timeline says what actually happens: the meeting rooms drop out of the pilot scope on Mar 15, get fixed during hypercare, and the Mar 17 cutover holds. That is a scope decision made in advance, while it is cheap. Without the dependency view, the same slip surfaces on pilot day as a surprise, and the team pays for it with a weekend. The two buffer days after cutover are also deliberate. A timeline that ends exactly at the deadline is a plan to be late.

## Automation, with guardrails

Automation should do the chasing so the lead does not have to, and it should never do the deciding. The rules I would enable on this project:

- **Stale blocker escalation.** An issue in Blocked for two business days with no comment gets a comment naming the unblock owner and a notification to the lead. It does not change status, priority, or dates.
- **Due soon, still Ready.** An issue due within one business day that has not started notifies its assignee and the lead. Starting work is a human decision; noticing it has not started is a machine job.
- **Weekly guardrail report.** The unassigned-non-backlog JQL above, plus Blocked issues missing an unblock owner, sent to the lead every Monday. Zero rows is the expected result, and the report still sends, because silence and "all clear" must not look the same.

The guardrails matter as much as the rules. Automation comments and notifies; it never closes an issue, never changes a priority, and never moves a due date, because those are commitments. Every rule has one owner and an audit log entry, and any rule that fires often enough to be ignored gets fixed or deleted. An automation nobody reads is just scheduled noise.

## Sprint or kanban?

This project runs as a sprint because it has a fixed external date and interdependent work: the pilot gates the cutover, and the team needs a commitment boundary to protect that sequence. The sprint is the 12 issues, and the backlog stays out of it. After cutover, the same project should switch to kanban. Support work like the printer bug arrives when it arrives, and forcing it into two-week commitments is theater. The WIP limits, the Blocked status, and the field rules all carry over unchanged; only the planning cadence changes. Choosing between sprint and kanban is choosing how work arrives, not choosing how disciplined the team is.

## Definition of done

Done means the same thing for every issue, written down where the transition can enforce it:

- Acceptance criteria on the issue are met, and the evidence is linked.
- Someone other than the assignee reviewed it (the In Review column is not optional).
- Anything a user touches has updated instructions, or the issue says why none are needed.
- Follow-up work discovered along the way is filed as its own issue, not left in a comment.
- For vendor work, the lead, not the vendor, moves it to Done.

## The point of the configuration

None of the four views is the project. The List audits the data, the Board manages flow, the Calendar exposes collisions, and the Timeline prices slip. The configuration underneath, types, workflow, field timing, WIP limits, permissions, and guarded automation, is what makes each view tell the truth. That layer is where admin and manager judgment lives, and it is the part I would want a hiring manager to see: not that I can move cards on a board, but that I can set up the board so the cards mean something.
