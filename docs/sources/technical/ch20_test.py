# Copyright (c) 2026 Nicola Fiorillo
# SPDX-License-Identifier: GPL-2.0-or-later

from build import arrow, box, c, desktop_results, distro_results, fig, note, p, test_results, table, term, text, ul, warn, zone


def cap(n, s=None):
    return f'<a href="#ch{n}{"s" + str(s) if s else ""}">chapter {n}{"." + str(s) if s else ""}</a>'


LEVELS = fig(
    box(330, 20, 240, 44, "live", "after install.sh, by the user", "grey", 12)
    + box(250, 72, 400, 44, "tests/vm", "VMs with GNOME, KDE Plasma, Cinnamon; root, real dialogs", "navy", 12)
    + box(170, 124, 560, 44, "tests/container · tests/distros",
          "Debian 13 and 21 other distributions with systemd, root, real ssh sessions", "navy", 12)
    + box(90, 176, 720, 44, "tests/engine.sh · tests/tui.py · tests/help-tui.py",
          "test mode, no root, temporary message store, virtual terminals", "blue", 12)
    + box(20, 228, 860, 44, "make unit · make analyze · make sanitizer · tests/fuzz",
          "internal parts, static analysis, AddressSanitizer and UBSan, libFuzzer", "dark", 12)
    + text(450, 300, "going up: closer to real use, slower; going down: faster, more repeatable", 11.5,
           "#475569", "600"),
    900, 318, "«FIG» — The levels of testing", "The tests")

S1 = p("Every statement about how RootSpeak behaves comes from a run. The tests are organised in levels: at the bottom "
       "the internal parts and the engine, fast and without root; at the top the test machine and the VM, where RootSpeak "
       "runs as root with real users, sessions and dialogs.", lead=True) + LEVELS + \
    p("Test figures are never written by hand: each suite records its result together with the commit and the "
      "<b>fingerprint</b> of the code under test (" + c("tools/fingerprint.sh") + ": SHA-256 of " + c("src/") + ", " + c("Makefile") + ", " + c("etc/") + ", " + c("install.sh") + " and " + c("tools/packages/") + "), and this table reads "
      "them every time the manual is generated. “Valid for the current code” says whether the recorded fingerprint "
      "is that of the code this manual describes.") + test_results() + \
    note("the container has no graphical session: the dialog scenario shows up there as “not tested” and is tested "
         "in the VM. The VM has no users with zsh, fish, ksh or dash: the shells are tested only in the container. "
         "In both, the system language is Italian on purpose: it proves that RootSpeak speaks English whatever the "
         "language of the session.")

S2 = p(c("tests/engine.sh") + " tests the engine in test mode, without root, on a fresh temporary message store for "
       "each case, with the programs in " + c("build/") + " (or in " + c("RSPEAK_BUILD") + ", for example the sanitizer "
       "build). Every defect that gets fixed adds checks that fail without the fix.", lead=True) + \
    table(["Group", "Checks"], [
        ["1. confirmations", "normal confirmation; write impossible (the message stays, the user is warned, no "
         "temporary file, the question comes back and then succeeds); confirmation already present (the first one "
         "is kept); confirmation recorded but not moved"],
        ["2. delivery", "normal sending to two recipients; copy not writable for one of them (error, the other one "
         "receives it, “sent, not delivered”, incomplete-sending marker); fault fixed and recovery; simulated "
         "interruption halfway; recovery that does not bring back a confirmed message; unsaved sending cancelled; "
         "sending in progress (lock held) left alone, then completed without duplicates; sending just started not "
         "cancelled"],
        ["3. states", c("--level") + " rejected; delivered after sending; no level in the message; postponement "
         "shown as a detail and not asked again at once; confirmed at the next login; " + c("rspeak list")
         + " with the recipients in the three states and no invented state; expired shown as “delivered, not "
         "confirmed (expired)”; a forged channel in a confirmation is shown as “?”"],
        ["4. expiry", "the question stops if the message expires while it is open, no confirmation recorded; a "
         "confirmation timed after the expiry of the reference copy is not valid and is not counted"],
        ["5. configuration", "the file is not executed as code; valid values read, invalid, unknown, zero and "
         "negative values ignored; the message declares " + c("format: 1")],
        ["6. purge", c("rspeak purge 7d") + " deletes a message from 10 days ago with its copies and confirmations, "
         "keeps the recent one and incomplete or in-progress sendings, rejects an invalid duration and one so large that "
         "it overflows, also in " + c("--expires")],
        ["7. agent", "PID written to " + c("rootspeak-agent.ready") + " when it is ready; the wake-up signal to that PID "
         "does not kill it; the file disappears on exit (only with a graphical session, otherwise skipped)"],
        ["8. English only", "whatever the language of the session, header, question, " + c("rspeak status")
         + ", errors and help are in English and the administrator's text is untouched; “s” is not a yes (the message "
         "is postponed), “Y” confirms; a confirmation from a terminal is shown as “terminal”"],
        ["9. second review", c("rspeak revoke") + " waits for a sending in progress; a confirmation later than the "
         "revocation is not valid, one in the same second is valid; copy removed while the user is answering; "
         "another user's terminal not written to; copy lost after an interruption rewritten by recovery; "
         "interrupted revocation and deletion completed; 5000 fake files in " + c("acks/") + " without slowdowns; "
         "a pipe in place of the confirmation; text over 65536 bytes rejected, of 65536 accepted; comments in "
         + c("rootspeak.conf")],
        ["10. reminder", "a postponed question does not come back at once; " + c("rspeak remind") + " brings it back; "
         "those who have confirmed are not reminded, and the command says so; a revoked message cannot be reminded"],
        ["11. arguments", "an extra argument is an error and nothing is done (" + c("remind 1 1") + ", "
         + c("list extra") + ", " + c("revoke 1 2") + ")"],
        ["12. zsh hook", c("rspeak send") + " warns about a zsh recipient when the hook line is missing, and only then; "
         "the exit code does not change"],
    ], "«TAB» — The groups of tests/engine.sh") + \
    p("At the end " + c("tests/engine.sh") + " writes " + c("tests/results/engine.json") + " with date, commit, "
      "fingerprint and counts; " + c("tools/check-docs.py") + " fails if that fingerprint is not the one of the "
      "current code. " + c("tests/unit-tests.c") + " (" + c("make unit") + ") tests the internal parts one by one: "
      "text cleaning (with invalid UTF-8), messages, configuration, event texts, channel and journal values.")

S3 = p(c("tests/container/run.sh") + " tests RootSpeak <b>for real</b> in an isolated test machine: a Debian 13 "
       "container with systemd running (logind, sshd), without root on the host system. RootSpeak is built there "
       "and installed with " + c("install.sh") + "; the users are " + c("admin") + " (group sudo), " + c("mario") + " and " + c("anna")
       + " (group developers), " + c("luca") + ", " + c("service") + " (without a shell) and four users with other "
       "shells: " + c("zeno") + " (zsh), " + c("fabio") + " (fish), " + c("kora") + " (ksh), " + c("dario")
       + " (dash). " + c("scenarios.py") + " runs as root, opens real ssh sessions with a terminal, answers the "
       "questions as a person would, measures the timings and records every result.", lead=True) + table(
    ["Area", "Scenarios"], [
        ["A. Access", "root sends; an administrator sends through sudo; an ordinary user cannot run "
         + c("rspeak") + ", not even the help"],
        ["B. Recipients", "user, list with duplicates, group, " + c("all") + " (root and nologin excluded), "
         + c("online") + ", non-existent user, empty group"],
        ["C. Delivery", "user logged out, then at login; user logged in (time to reach the terminal); ssh without a "
         "terminal; two sessions, confirmation in one stopping the other"],
        ["D. Confirmation", "postponement, reminder at the prompt, reminder by the administrator, question again at "
         "login, confirmation with its channel"],
        ["E. Expiry and revocation", "expired message not shown; revocation with the question pending; revocation "
         "before login"],
        ["F. Faults", "copy not writable and recovery; " + c("rspeak send") + " killed with SIGKILL halfway; user "
         "folder left owned by root; " + c("rspeak revoke") + " during a sending to many users; recovery concurrent "
         "with a sending in progress; confirmation not writable"],
        ["G. Security", "mailbox turned into a link to " + c("/etc") + "; escape sequences; forged "
         "confirmation; " + c("RSPEAK_TEST") + " from an ordinary user"],
        ["J. Log", c("rspeak log") + " rebuilds the history; the confirmation carries the " + c("_UID") + " of whoever "
         "wrote it; a fake event written by a user is flagged and a newline in it does not make a second line"],
        ["T. TUI", c("rspeak") + " on its own as root: list with the recipients in the three states, detail and "
         "history, exit"],
        ["K. Shells", "zsh, fish, ksh and dash: question at login; text on sending; question at the prompt in zsh "
         "and fish, not in ksh and dash"],
        ["L. Language", "a user whose session is in Italian: header, question and answer in English, “y” confirms"],
        ["H. Performance", "sending to everybody (about sixty users); " + c("list") + " with 10 messages; "
         + c("status")],
        ["I. Desktop", "not tested in the container (no graphical session); tested in the VM"],
        ["P. Packages", "only with " + c("RSPEAK_RELEASE") + ": the package installed by the package manager, "
         "command of root and the administrators, hook lines; the package manager's own check; reinstalling keeps "
         "messages, configuration and hooks; " + c("install.sh") + " refuses; removal; the package over the archive, keeping its settings without asking; "
         + c("apt purge") + " (other managers: removal keeps the messages)"],
    ], "«TAB» — The real-world scenarios") + \
    p(c("tests/vm/run.sh") + " runs the same scenarios in a <b>virtual machine with a desktop</b>, on the test "
      "server (QEMU with KVM, without root or libvirt), plus the dialog scenarios. Each desktop is a profile in "
      + c("tests/vm/desktops/") + ": the cloud image of its distribution, the packages of the desktop, the automatic "
      "login of " + c("sara") + " (GDM, SDDM or LightDM) and the accessibility settings. " + c("prepare.sh")
      + " builds the base disk of a profile once with cloud-init (" + c("users.sh") + " adds the users), and again "
      "when the profile changes; each run starts from a clean copy of it, builds RootSpeak in the VM and puts the "
      "system and the desktop in Italian. The dialog buttons are pressed through the desktop's accessibility ("
      + c("desktop.py") + ", AT-SPI), as a person would, and the screenshots come from the QEMU monitor ("
      + c("capture.py") + ").") + desktop_results() + p("Cinnamon is tested on Ubuntu 24.04, the base of Linux "
      "Mint 22, because Mint publishes no cloud image; Rocky Linux 9 runs with SELinux enforcing, as RHEL ships "
      "it. The measurements of each run are in " + c("tests/vm/results/report.md") + " (Debian) and in "
      + c("tests/vm/desktops/results/") + ".") + table(
    ["Scenario", "What is checked and measured"], [
        ["I1 · the dialog appears by itself after sending", "seconds to the dialog"],
        ["I2 · “I have read it” closes the dialog and records the confirmation (desktop)", "state of the recipient"],
        ["I12 · desktop session in Italian: the dialog is in English", "title and button of the dialog"],
        ["I3, I4 · “Later”, then the dialog comes back (test postponement: 1 minute)", "seconds until it comes back"],
        ["I11 · " + c("rspeak remind") + " after “Later”: the dialog comes back at once", "seconds until it comes back"],
        ["I5 · confirmation from a terminal with the dialog open", "seconds until the dialog closes"],
        ["I6 · revocation with the dialog open", "seconds until the dialog closes"],
        ["I7 · two messages, one dialog after the other, oldest first", "order and confirmations"],
        ["I8 · agent not running: " + c("rspeak send") + " starts it", "seconds to the dialog"],
        ["I9 · message while the desktop is closed, then graphical login", "seconds after the login restarts"],
        ["I10 · “I have read it”, then logout as soon as zenity has the answer", "confirmation recorded; "
         "seconds from the click to the answer"],
        ["I13 · logout with the dialog open", "no postponement: the dialog comes back first at the next login"],
    ], "«TAB» — The desktop scenarios in the VM") + ul([
    c("RSPEAK_TEST_ONLY=i_desktop") + " runs only the desktop scenarios.",
    "Each run writes " + c("results.json") + " and " + c("report.md") + " to " + c("tests/container/results/")
    + " and " + c("tests/vm/results/") + ", with the measurements of every scenario.",
])

DISTROS = fig(
    box(20, 44, 250, 56, "tests/distros/run.sh", "on the PC: code to the server, results back", "dark", 12)
    + arrow(270, 72, 330, 72)
    + box(330, 44, 550, 56, "test server: 4 test machines at a time",
          "one image per distribution, kept on the SSD", "navy", 12)
    + arrow(605, 100, 605, 128)
    + box(330, 128, 550, 56, "in each: setup.sh, then build, install.sh, scenarios.py",
          "apt · dnf · zypper · pacman; or the package, with RSPEAK_RELEASE", "blue", 12)
    + arrow(330, 156, 270, 156)
    + box(20, 128, 250, 56, "tests/distros/results/", "one folder per distribution, summary.json", "grey", 12),
    900, 204, "«FIG» — The compatibility tests on the distributions", "tests/distros")

S3B = p(c("tests/distros/run.sh") + " runs the same real-world scenarios on every distribution listed in "
        + c("tests/distros/list") + ": the families of Debian and Ubuntu, Fedora, RHEL and its rebuilds (CentOS "
        "Stream, Rocky, Alma, Oracle; RHEL itself through its free UBI images), SUSE (openSUSE and SLES) and Arch. "
        "Only distributions with systemd: RootSpeak relies on logind and " + c("systemd-run") + ".", lead=True) + DISTROS + \
    p("Each distribution gets its own image, built from the official image of the distribution by the same "
      + c("tests/container/Containerfile") + " with " + c("tests/container/setup.sh") + ": the package manager tells "
      "the family, and the script installs the compiler, sshd, the shells and the test users. The administrators' "
      "group is the one of the distribution (" + c("sudo") + " or " + c("wheel") + "). RootSpeak is then "
      "<b>built inside the machine</b>, with the compiler and the libraries of that distribution, and installed with "
      + c("install.sh") + "; with " + c("RSPEAK_RELEASE=build/release") + " the machine gets instead the package of "
      "its family from " + c("tools/release.sh") + ", installed by its package manager without network ("
      + c("tests/container/package.sh") + "), and the package scenarios (P) run last. The images carry the fingerprint of the preparation: a change to "
      + c("setup.sh") + " builds them again.") + \
    p("A shell that a distribution does not package (ksh on Arch, or the shells missing from the limited "
      "repositories of RHEL's UBI images) is “not tested”, not failed; so is a login shell that already stops on the distribution's own files before reaching "
      "RootSpeak (dash on Fedora and RHEL: " + c("/etc/profile.d/lang.sh") + " is not POSIX).") + distro_results() + \
    ul(["The runs go on the test server (192.168.0.2), four distributions at a time (" + c("RSPEAK_PARALLEL")
        + "); the images live in " + c("/media/ROOTSPEAK/distros/storage") + ", on the SSD, because the server's "
        + c("/") + " is in RAM.",
        c("tests/distros/run.sh fedora-44 arch") + " runs only some of them; the results are in "
        + c("tests/distros/results/") + " (" + c("summary.md") + ", and the " + c("report.md") + " of each one).",
        "The desktop of other distributions is tested in a VM (" + c("tests/vm") + "), not here."])

S4 = p("The two full-screen interfaces are tested on a pseudo-terminal, pressing keys as a person would and checking "
       "the last screen drawn after each one.", lead=True) + table(["Test", "Check"], [
    ["opening", "list with bar and sentence, correct size; no invented state"],
    [c("Enter") + ", " + c("Tab"), "detail with the recipients and the state from " + c("rspeak status") + "; history "
     "from the log"],
    [c("n") + ", " + c("Ctrl+E") + ", " + c("Ctrl+S"), "form, preview of the recipients, text on two lines; the "
     "text goes through the editor and comes back; confirmation with recipients, title and expiry; sending result "
     "in a single dialog; the message is in the message store and at the top of the list"],
    [c("m") + ", " + c("r"), "reminder confirmed with " + c("y") + " and carried out; confirmation before revoking, "
     "revocation cancelled with " + c("n") + ", not confirmed by " + c("s") + ", then carried out with " + c("y")
     + ": “[revoked]” in the list and in the message store"],
    [c("/"), "the search shows only the messages containing the text"],
    ["80 × 24", "bar and “confirmed/total” instead of the sentence"],
    [c("q"), "clean exit"],
    ["60 × 15, pipe", "no TUI: the help"],
], "«TAB» — The tests of tests/tui.py") + table(["Test", "Check"], [
    ["opening at 100 × 30", "alternate screen, frame, Info tab"],
    [c("→"), "Commands tab"],
    [c("3"), "Options tab"],
    [c("4") + " " + c("G"), "end of the Examples tab"],
    [c("PgUp") + " " + c("g"), "start of the tab"],
    ["resize to 70 × 20", "20 lines of 70 columns"],
    [c("q"), "back to the main screen, exit with code 0"],
    ["terminal 40 × 8", "manual-style page through the pager"],
], "«TAB» — The tests of tests/help-tui.py") + \
    p(c("tools/tui-screenshots.sh") + " uses the test machine to capture the real TUI screens shown in "
      + cap(14) + ": the colours are the ones the administrator sees.")

S5 = table(["Check", "Fails if"], [
    ["manuals up to date", "the two manuals in " + c("docs/") + " differ from the ones regenerated from the sources"],
    ["reference", "a command or option entry of the built-in help is missing from the user manual, has a different "
     "description from the source text in " + c("src/help.c") + ", or the manual documents one that does "
     "not exist"],
    ["file map", "a code file does not appear in the map in " + cap(3, 1) + ", or the map lists one that does not "
     "exist"],
    ["version", c("RSPEAK_VERSION") + " does not appear in both manuals"],
    ["common style", "a manual does not embed " + c("docs/sources/style.css") + " and " + c("docs/sources/manual.js")
     + " as they are"],
    ["links", "a " + c("#anchor") + " link does not lead to any id"],
    ["tests", "the last run of " + c("tests/engine.sh") + " does not have the fingerprint of the current code, or "
     "has failed checks"],
], "«TAB» — The checks of tools/check-docs.py") + \
    p(c("tools/check-docs.py") + " is the last step before recording a change (" + cap(3, 5) + "): if it passes, "
      "it prints “documentation aligned” with the number of help entries, the number of files in the map and the "
      "version.")

S6 = p("Before the rewrite in C, the 0.1.0 prototype was tested <b>live</b> on Debian 13 with GNOME 48 on "
       "Wayland, with two accounts. On 1 October 2026 the C version, as RootSpeak, was tested live on the user's PC "
       "(Debian 13 with GNOME, after " + c("./install.sh") + "): sending from the administrator's session to the "
       "account " + c("user") + " logged in on the desktop, the dialog, “I have read it” and " + c("rspeak status")
       + " “confirmed … (desktop)”; a second message postponed with “Later”, brought back with " + c("rspeak remind")
       + " and then confirmed. The same day, with the English-only build: the question in a desktop terminal, confirmed "
       "with “y” (" + c("terminal pts/2") + "); a sending from an administrator connected over ssh; " + c("rspeak revoke")
       + " before any answer; the TUI opened over ssh from a phone. Not yet tested live with the C version: expiry, "
       "and the question in a terminal opened over ssh.", lead=True) + table(["Tested (0.1.0 prototype)", "How"], [
    ["immediate dialog for a logged-in user", "live"],
    ["dialog at login for a user who was not logged in", "live, with a second account"],
    ["text and question in the terminal, also over ssh", "live, with " + c("ssh user@localhost")],
    ["single confirmation across dialog and terminal", "live"],
    [c("list") + ", " + c("status"), "live"],
    [c("revoke") + " with a pending question, expiries, errors, text cleaning", "in test mode"],
], "«TAB» — The live tests") + \
    warn("live tests as root are run by whoever has the root password, after " + c("./install.sh") + "; in tests "
         "run by those working on the code, test mode must always be set (" + cap(4, 4) + ").")

S7 = p("A root program in C that reads user data must have no memory errors. Besides the behaviour tests, "
       "version 0.2.0 has these defences, to be run again whenever the code that reads data changes.",
       lead=True) + table(["Defence", "How it is run", "What it found"], [
    ["all gcc warnings as errors, and the compiler hardening (" + cap(16, 3) + ")", c("make"),
     "nothing to fix: the code was written that way from the start"],
    ["tests of the internal parts (" + c("tests/unit-tests.c") + ")", c("make unit"), "—"],
    ["AddressSanitizer and UBSan on all the engine and help tests, with reports written to files (none allowed)",
     c("make sanitizer") + ", then " + c("RSPEAK_BUILD=build-san tests/engine.sh"), "no memory errors"],
    ["gcc static analysis", c("make analyze"), "pipes not closed in an error path of " + c("as_user")
     + " (fixed); 3 false alarms remain about the copies of the standard descriptors in a child that exits at once"],
    ["fuzzing with libFuzzer, in a container with clang, of four targets: text cleaning, message format, output "
     "of the mailbox reading, configuration",
     c("tests/fuzz/run.sh SECONDS"), "a function that assumed an already zeroed structure (fixed); then "
     "30 minutes without defects"],
    ["comparison with the prototype: text cleaning in C and in bash on 2000 random texts", "(before removing the "
     "prototype)", "identical results"],
], "«TAB» — The defences of the C code") + \
    note("the results of static analysis, sanitizers and fuzzing have no results file with the fingerprint: they "
         "are those of the last run made at the time of the rewrite (30 September 2026).")

CHAPTER = ("Tests and checks", [
    ("The tests and their results", S1),
    ("The engine: tests/engine.sh", S2),
    ("For real: the test machine and the VM", S3),
    ("On other distributions: tests/distros", S3B),
    ("The interfaces: tests/tui.py and tests/help-tui.py", S4),
    ("The documentation: tools/check-docs.py", S5),
    ("Live tests", S6),
    ("The defences of the C code", S7),
])
