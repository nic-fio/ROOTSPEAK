# Copyright and third-party components

Copyright (c) 2026 Nicola Fiorillo (https://nicfio.it)

RootSpeak - Advanced Messaging System for Linux - is free software, released
under the **GNU General Public License, version 2 or (at your option) any later
version** (GPL-2.0-or-later). See [LICENSE.md](LICENSE.md). It comes with no
warranty.

The GPL applies from version 0.2.2 on. Whoever has a copy of version 0.2.1 or
of an earlier version may use it under the licences it was received with:

- PolyForm Noncommercial License 1.0.0
  ([LICENSE-PolyForm-Noncommercial-1.0.0](LICENSE-PolyForm-Noncommercial-1.0.0));
- version 0.2.1: RootSpeak Source-Available Licence ([LICENSE-0.2.1](LICENSE-0.2.1));
- version 0.2.0: RootSpeak Freeware Licence ([LICENSE-0.2.0](LICENSE-0.2.0)).

## Third-party components

These components keep their own licences: the terms above apply to RootSpeak
itself, not to them.


RootSpeak neither embeds nor distributes third-party code: `rspeak`,
`rootspeak-user`, the shell hooks and the manuals are written for this
project. The style of the manuals comes from IR_Service, another project by
the same author.

It uses, without including them, programs and libraries already present on
the system, each with its own licence:

| Component | How RootSpeak uses it | Licence |
|---|---|---|
| libsystemd | dynamically linked to `rspeak` and `rootspeak-user` (journal, logind sessions) | LGPL-2.1 or later |
| zenity, notify-send | started as external programs, for the confirmation dialog on the desktop | LGPL-2.1 or later |
| Pygments | only to generate the manuals (code highlighting) | BSD 2-Clause |
