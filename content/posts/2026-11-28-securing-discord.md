---
title: Securing Discord (and Keeping It That Way)
slug: securing-discord
date: 2026-11-28
summary: Discord is not private by design, but the install, the account, and what other users can see are all yours to lock down. How to do it once, the app-versus-web trade-off, and the five-minute monthly check that keeps it that way.
tags: [discord, security, privacy]
pinned: false
---

Discord is not private by design. It logs your IP address, your device, your activity, and your messages on its servers, and no setting changes that. What you can control is everything around that: the install, the account, and what other users can see and do to you. This is the checklist I worked through for my own account, written up so I can re-run it in five minutes a month.

This is practitioner advice, not a sponsored roundup. There are no affiliate links here. Settings names vary slightly by platform and Discord version — the paths below are the ones I checked on November 28, 2026, on desktop. If a toggle has moved, search Settings for its name.

## TL;DR

- **Install:** only from [discord.com/download](https://discord.com/download), verify the Discord Inc. signature on Windows, let it auto-update, and install no mods, plugins, or themes.
- **Account:** unique password from a password manager, 2FA with an authenticator app (not SMS), backup codes saved offline, and never scan a QR code someone sends you for "free Nitro".
- **Privacy:** turn off DMs from server members, filter all DMs for spam, friend requests from Friends of Friends only, and turn off the "use my data to improve / personalize Discord" toggles.
- **App vs web:** web is enough for most people, and it is the better privacy default. The desktop app only wins for system-wide push-to-talk, the game overlay, and heavier voice and streaming.
- **Keep it that way:** a five-minute monthly check of sessions, authorized apps, connections, and those toggles.

The whole job, in order:

<div style="max-width:560px; margin:0 auto 14px; text-align:center;">
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>1. Install clean</strong><br><span style="color:var(--text-secondary);">Official download only, no mods or plugins</span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>2. Lock the account</strong><br><span style="color:var(--text-secondary);">Unique password, authenticator-app 2FA, audit sessions</span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>3. Tighten privacy</strong><br><span style="color:var(--text-secondary);">Server DMs off, spam filter on, data toggles off</span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>4. Monthly check</strong><br><span style="color:var(--text-secondary);">Five minutes: sessions, apps, connections, toggles</span></div>
</div>

## Install clean

The most common way a Discord account gets stolen is not a Discord breach. It is a bad installer, a mod, or a plugin that steals the login token straight out of the app.

- **Download only from discord.com/download.** Never a mirror, a YouTube link, or a "cracked" copy. Discord does not publish installer hashes, so the official site over HTTPS is the check.
- **On Windows, verify the signature.** Right-click the installer, Properties, Digital Signatures — it should read Discord Inc.
- **Let it auto-update and restart it regularly.** Do not disable updates to avoid a redesign you dislike. Updates are also the security patches.
- **Run it as a standard user, not as admin.** Discord does not need admin rights to chat.
- **No BetterDiscord, Vencord, plugins, or random themes.** These are the classic token-stealers, and they violate Discord's Terms of Service. A plugin can read everything the app can, including your token, and a token is a login without a password or 2FA. If you would not run a random browser extension with full access to your email, do not run a random Discord plugin either.

## Lock the account

This is the same order as [choosing a password manager](/blog/choosing-a-password-manager/): the manager first, then the second factor, then the audit.

- **Unique password, in a password manager, never reused.** If Discord is ever breached, a reused password is what turns that breach into every other account falling with it.
- **Two-factor authentication with an authenticator app, not SMS.** SMS codes can be intercepted or SIM-swapped; an app code cannot. Turn it on under User Settings, My Account, and save the backup codes offline — in your password manager, not in a screenshot on your desktop.
- **Never scan a QR code someone sends you.** Discord's QR login is only for logging in, and scanning a code an attacker sends you logs them into your account, bypassing your password and your 2FA. The usual bait is "free Nitro". If you ever scan one by mistake, change your password immediately — that invalidates the token and logs out every device.
- **Audit what is already connected.** User Settings, Authorized Apps: deauthorize anything you do not recognize or no longer use. User Settings, My Account, Sessions (or Logged-in Devices): remove any device you do not recognize. Do this once now, and again in the monthly check below.

## Tighten the privacy settings

These are under User Settings, Privacy & Safety and Data & Privacy. They decide who can reach you and what Discord does with your data.

- **Server DMs off.** Under Server Privacy Defaults, turn off "Allow direct messages from server members". Without it, anyone who shares a server with you can DM you, and unsolicited DMs from a shared server are the most common phishing vector on Discord — fake giveaways, fake staff, fake appeal links. This only applies to servers you join after changing it, so repeat it per-server for the ones you are already in: right-click the server, Privacy Settings.
- **DM spam filter on.** Set it to Filter all direct messages, so suspected spam goes to a separate inbox instead of your main one.
- **Friend requests: Friends of Friends only.** Not Everyone. Server Members is the middle option if you need people in shared servers to be able to add you.
- **Turn off the data toggles.** Under How Discord Uses My Data, turn off "Use data to improve Discord" and "Use data to personalize my Discord experience", plus the sponsored-content toggles underneath them. Turning them off stops new collection; it does not delete what Discord already gathered while they were on.
- **Activity off, unless you want it on.** Under Activity Privacy, turn off "Display current activity as a status message" and "Allow friends to join your game" if you do not want your game and app activity broadcast to your friends list.
- **Connections: remove what you do not need.** Spotify, Xbox, Steam, and the rest expose activity and link your accounts together. Keep only the ones you actually use.
- **On mobile: Sync Contacts off, and discovery by phone and email off.** Discord does not need your address book to work.

## App vs web

The desktop app is built with web technologies, so the browser version shares most of the same interface. The differences are in voice, streaming, and how persistent the thing is on your machine.

| | Web — discord.com/app | Desktop / mobile app |
|---|---|---|
| Chat, voice, video, screen share | Yes, in a modern browser | Yes |
| Push-to-talk | Only while the Discord tab is focused | System-wide, works while gaming |
| Game overlay / Rich Presence | No overlay, limited game detection | Yes |
| Stream quality | Cannot be adjusted in the browser | Adjustable, up to 4K/60fps on Nitro |
| Screen-share audio | Partial in Chrome, poor elsewhere | Reliable on Windows and macOS |
| Noise suppression (Krisp) | Limited to desktop Chrome / Firefox | Built in, desktop-first |
| Notifications / background | Stops when you close the tab | Native, runs in the background |
| Privacy default | Better — sandboxed by the browser, no auto-start, clear cookies and site data to wipe it, use a separate browser profile for maximum isolation | Same Discord collection, plus a persistent local cache and background process; extra attack surface from mods and plugins |
| Install / updates | None — updates with your browser | ~300 MB install, auto-updates |

The account privacy settings are identical either way, so the checklist above applies whichever you choose.

Work down the list until one answers yes:

<div style="max-width:560px; margin:0 auto 14px; text-align:center;">
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>Want private-er and simpler, mostly chatting?</strong><br><span style="color:var(--text-secondary);">Yes → <strong>Web</strong></span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>Game or stream daily and need push-to-talk, overlay, or high-quality streaming?</strong><br><span style="color:var(--text-secondary);">Yes → <strong>Desktop app</strong></span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px; background:var(--bg-secondary);"><strong>On a phone?</strong><br><span style="color:var(--text-secondary);">Yes → <strong>Mobile app</strong> — web works but is cramped</span></div>
  <div style="font-size:18px; color:var(--text-secondary); margin:2px 0;">↓</div>
  <div style="border:1px solid var(--border-color); border-radius:8px; padding:10px 14px;">None of the above? Web is the default — chat, voice, video, and screen share all work, with no install to keep updated.</div>
</div>

## Keep it that way — five minutes a month

A locked-down account drifts. Discord moves toggles in updates, new apps get authorized, old servers accumulate strangers. The monthly check:

| When | Do this | Time |
|---|---|---|
| Monthly | Sessions / Logged-in Devices — remove anything unfamiliar; Authorized Apps — deauthorize anything unused; Connections — remove anything unneeded | 5 min |
| Monthly | Re-check the data toggles after big Discord updates — they move and sometimes reset | 5 min |
| Monthly | Leave servers you no longer use; fewer servers, fewer strangers who can reach you | 5 min |
| When it happens | Messages you did not send, or a login you do not recognize — change your password first (that logs out all devices), then re-check 2FA and Authorized Apps | As needed |

Printable version of this checklist: [Discord Security Checklist (PDF)](/static/pdfs/discord-security-checklist.pdf) — one page, tick it off each month. It matches the table above; if Discord changes a setting, this post and the PDF are updated together.

## The short version

Download it only from Discord, install nothing extra on top of it, give it a unique password and an authenticator-app second factor, turn off server DMs and the data toggles, and re-check sessions and authorized apps once a month. Discord will still collect what Discord collects — but nobody else will be able to walk in through the front door.

*Settings checked November 28, 2026. Discord renames and moves these toggles; search Settings for a toggle name if a path above has moved.*
