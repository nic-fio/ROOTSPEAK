# Copyright (c) 2026 Nicola Fiorillo
# SPDX-License-Identifier: GPL-2.0-or-later

from build import arrow, box, c, code, diamond, fig, flow, note, p, path, seq, table, term, text, ul, warn


def cap(n, s=None):
    return f'<a href="#ch{n}{"s" + str(s) if s else ""}">chapter {n}{"." + str(s) if s else ""}</a>'


S1 = p(c("cmd_send") + " in " + c("src/rspeak.c") + " checks everything it can check <b>before</b> "
       "writing to the message store: options, text, expiry, recipients. An error at this stage ends with "
       + c("die") + " and leaves nothing behind.", lead=True) + table(["Option", "Value", "Check"], [
    [c("--to DEST"), "recipients separated by commas", "mandatory (“missing --to”); resolved after the text ("
     + cap(6, 1) + ")"],
    [c("--title TITLE"), "one line", "cleaned like the text; newlines and tabs become spaces"],
    [c("--expires DURATION"), c("30m") + ", " + c("2h") + ", " + c("3d") + " or a date",
     "computed at once; it must be in the future (“the expiry is already in the past”)"],
    [c("--file FILE"), "the text from a file", "read up to 64 MiB; it counts only if there is no text on the command "
     "line"],
    [c("--"), "—", "end of options: whatever follows is text even if it starts with " + c("-")],
], "«TAB» — The options of rspeak send") + ul([
    "Options end at the first argument that is not an option: from there on the arguments, joined by a "
    "space, are the text. Without text and without " + c("--file") + " the text is read from stdin (at most 64 MiB).",
    "An unknown option (“unknown option: --level”) or one without a value (“missing value for --to”) ends at once. " + c("--level") + " belonged to version 0.1.0 and is rejected (" + c("tests/engine.sh")
    + ", group 3).",
    "A duration is a number followed by " + c("m") + ", " + c("h") + " or " + c("d") + "; everything else is "
    "interpreted by " + c("date -d … +%s") + " in a child process (for example " + c("\"2026-10-04 12:00\"") + "). "
    "A number so large that the seconds could not be computed is not a duration (“invalid expiry”). "
    "Dates in words are those understood by " + c("date") + ", in English.",
    "Trailing newlines are removed from the text, which is then cleaned (" + cap(8, 7) + "). A text made only of "
    "spaces is an “empty message”; beyond 65536 bytes, after cleaning, it is a “message too long”: the desktop "
    "dialog receives the text as an argument to zenity, and Linux does not accept an argument larger than 128 KiB.",
])

SEND = fig(
    box(20, 40, 150, 56, "prepare_store", "var, users, sent", "dark", 12)
    + box(190, 40, 130, 56, "next_id", "flock on .seq.lock", "dark", 12)
    + box(340, 40, 130, 56, "lock + marker", "lock, incomplete", "navy", 12)
    + box(490, 40, 180, 56, "msg, recipients", "write_atomic, sync", "navy", 12)
    + box(690, 40, 190, 56, "for each recipient", "in alphabetical order", "blue", 12)
    + diamond(785, 150, 170, 60, "revoked?", "amber")
    + box(560, 204, 170, 56, "deliver_copy", "as U, verified", "blue", 12)
    + box(370, 204, 170, 56, "terminals", "text, at most 3 s each", "blue", 12)
    + box(180, 204, 170, 56, "wake_agent", "SIGUSR1 or systemd-run", "blue", 12)
    + box(20, 204, 140, 56, "delivery", "user date n", "green", 12)
    + box(20, 300, 250, 56, "SENT event", "list of recipients, author", "soft", 12)
    + diamond(420, 328, 180, 60, "missing copies?", "amber")
    + box(560, 300, 150, 56, "die, exit 1", "incomplete stays", "grey", 12)
    + box(730, 300, 150, 56, "syncfs, sync", "incomplete removed", "green", 12)
    + arrow(172, 68, 188, 68) + arrow(322, 68, 338, 68) + arrow(472, 68, 488, 68) + arrow(672, 68, 688, 68)
    + arrow(785, 98, 785, 118)
    + path([(700, 150), (645, 150), (645, 202)], "#0050C0", False, "no", 672, 142)
    + arrow(558, 232, 542, 232) + arrow(368, 232, 352, 232) + arrow(178, 232, 162, 232)
    + path([(870, 150), (890, 150), (890, 286), (282, 286), (282, 312), (274, 312)], "#b45309", True,
           "yes: stops", 840, 236)
    + arrow(145, 262, 145, 298) + arrow(272, 328, 328, 328)
    + arrow(512, 328, 558, 328, "#475569", False, "yes", 535, 318)
    + path([(420, 360), (420, 372), (805, 372), (805, 358)], "#16a34a", False, "no", 610, 366),
    900, 390, "«FIG» — The sequence of rspeak send", "A send, step by step")

S2 = p("After the checks, sending is a fixed sequence. The order is chosen so that every interruption leaves a "
       "state that the next command can recognise and repair.", lead=True) + SEND + table(["Step", "What",
                                                                                               "Why here"], [
    ["1", c("prepare_store") + ": creates " + c("/var/lib/rootspeak") + ", " + c("users/") + " (" + c("755") + ") and "
     + c("sent/") + " (" + c("700") + ") if missing", "RootSpeak also works without " + c("install.sh")
     + " (test mode)"],
    ["2", c("next_id") + ": the number and the folder " + c("sent/ID/"), "under flock: unique numbers ("
     + cap(5, 3) + ")"],
    ["3", c("sent/ID/lock") + " taken exclusively, then the marker " + c("incomplete"), "from here on recovery, "
     "revocation and deletion know that a send is in progress"],
    ["4", c("msg") + " and " + c("recipients") + " with " + c("write_atomic") + "; " + c("fsync") + " of "
     + c("incomplete") + ", of " + c("sent/ID/") + " and of " + c("sent/"), "message, recipients and marker on disk "
     "before any delivery"],
    ["5", "for each recipient: if " + c("revoked") + " exists, stop; otherwise copy, terminals, wake-up, "
     "line in " + c("delivery") + ", event " + c("DELIVERED"), "a revocation stops the send at the next recipient"],
    ["6", "event " + c("SENT") + " with the list of recipients and the author", "after the deliveries: in the log "
     "the send appears last"],
    ["7a", "missing copies: “Message N delivered to X of Y recipients.”, then " + c("die") + " with the names",
     c("incomplete") + " stays; the lock is released on exit; the next command retries"],
    ["7b", "everything delivered: " + c("syncfs") + " of " + c("users/") + ", " + c("fsync") + " of " + c("sent/ID/")
     + ", " + c("incomplete") + " removed, " + c("fsync") + " again", "when the marker disappears, copies and "
     "deliveries are on disk"],
], "«TAB» — The steps of sending") + term(
    "admin@server:~$ sudo rspeak send --to @developers --title Maintenance --expires 1d \\\n"
    "    \"On Saturday from 8 am to 12 noon the server will be off for disk maintenance.\"\n"
    "Message 12 sent to 2 users.",
    "A successful send")

DELIVERY = fig(
    box(20, 70, 170, 56, "prepare_mailbox", "root: users/U 700, lchown", "navy", 12)
    + box(230, 70, 150, 56, "as_user", "20 s", "dark", 12)
    + diamond(480, 98, 150, 64, "already read?", "amber")
    + box(580, 20, 150, 50, "result 0", "nothing to write", "green", 12)
    + box(580, 120, 150, 56, "inbox/ID.tmp", "O_EXCL, O_NOFOLLOW", "blue", 12)
    + box(750, 120, 130, 56, "rename, stat", "regular, not empty", "blue", 12)
    + box(750, 20, 130, 50, "delivery", "only if result 0", "green", 12)
    + arrow(192, 98, 228, 98) + arrow(382, 98, 403, 98)
    + path([(480, 66), (480, 45), (578, 45)], "#16a34a", False, "yes", 500, 38)
    + path([(557, 98), (570, 98), (570, 148), (578, 148)], "#0050C0", False, "no", 590, 106)
    + arrow(732, 148, 748, 148) + arrow(815, 118, 815, 72, "#16a34a") + arrow(732, 45, 748, 45, "#16a34a"),
    900, 196, "«FIG» — deliver_copy: the copy is written as the user and verified", "Verified delivery")

S3 = p("“Delivered” means that the copy <b>was</b> in the mailbox, verified, at the time of delivery. "
       + c("deliver_copy") + " in " + c("src/store.c") + " writes and checks in the same child process; "
       "only if it succeeds does " + c("rspeak send") + " record the line in " + c("delivery") + ".", lead=True) + DELIVERY + ul([
    "Root prepares only " + c("users/U") + " (" + cap(7, 1) + "); the subfolders and the copy are written by the "
    "child with U's identity.",
    "If the message is already in " + c("read/") + " or " + c("acks/") + " the copy is not rewritten: recovery does "
    "not present again to a user a message already read or confirmed (" + c("tests/engine.sh") + ", group 2).",
    "The copy is born as " + c("inbox/ID.tmp") + " and becomes " + c("inbox/ID") + " through a rename: "
    + c("rootspeak-user") + ", which lists only names made of digits, never sees a half-written file.",
    "A failure for one recipient (mailbox not writable, link to " + c("/etc") + ", timeout) does not "
    "stop the others: the event " + c("NOT_DELIVERED") + " goes to the log and sending continues (scenario F1).",
])

S4 = p("For each terminal from " + c("user_terminals") + " (" + cap(6, 3) + "), " + c("rspeak send") + " writes the "
       "formatted text, in English whatever the language of the session. Writing to the terminal does not count "
       "as confirmation: the question comes at the next prompt.", lead=True) + term(
    "\n── RootSpeak · Message from the administrator · Maintenance · 30/09 16:55 ──\n"
    "On Saturday from 8 am to 12 noon the server will be off for disk maintenance.\n"
    "────────────────────────────────────────",
    "The text written to a user's terminal: header with title and date, then the text") + \
    table(["Step", "What", "Why"], [
        [c("terminal_text"), "header with title and date, text, closing line; every " + c("\\n")
         + " becomes " + c("\\r\\n"), "the terminal may be in raw mode, for example inside an editor"],
        [c("write_terminal"), "opens with " + c("O_WRONLY|O_NOCTTY|O_NONBLOCK") + "; " + c("fstat")
         + " of the <b>opened</b> terminal: a character device whose owner is the recipient",
         "between the search and the open, " + c("/dev/pts/N") + " may pass to another user"],
        ["writing", "in pieces, with a " + c("poll") + " of 100 ms between attempts, for at most 3 seconds for all the "
         "terminals of a user together; after that each one is still tried once",
         "a blocked terminal (Ctrl+S, slow network), or thousands of them, do not stop the send"],
        ["count", "the terminals written in full end up in the " + c("delivery") + " line", "“written to 2 "
         "terminals” in " + c("rspeak status")],
    ], "«TAB» — Writing to the terminals") + \
    note("in test mode the only «terminal» is the file " + c("RSPEAK_TEST_TTY") + ", and the check on the file type "
         "is skipped; the one on the owner remains: " + c("tests/engine.sh") + " (group 9) checks that "
         + c("/dev/null") + ", owned by root, is not written to.") + \
    p("At the end " + c("rspeak send") + " (" + c("warn_zsh_hook") + ") writes one warning on standard error if a "
      "recipient's login shell (" + c("pw_shell") + ") is zsh and the system zshrc (" + c("/etc/zsh/zshrc") + " if "
      + c("/etc/zsh") + " exists, otherwise " + c("/etc/zshrc") + ") has no line marked " + c("# RootSpeak hook")
      + ": it gives the consequence and the command " + c("sudo LIBDIR/rootspeak-setup hooks-on") + ". The send and the "
      "exit code do not change; the TUI shows the warning in the window of the outcome.")

WAKE = seq([("rspeak send", "root", "navy"), ("child as U", "5 s", "dark"), ("U's agent", "ppoll", "blue"),
            ("systemd --user", "of U", "soft")], [
    ("note", 0, "graphical_session(U)?"),
    (0, 1, "as_user(op_wake)"),
    ("note", 1, "PID in rootspeak-agent.ready"),
    ("note", 1, "cmdline = …/rootspeak-user agent?"),
    (1, 2, "kill(PID, SIGUSR1)"),
    ("note", 2, "wait is interrupted".ljust(22)),
    ("sep", "no ready agent".ljust(20)),
    (0, 3, "systemd-run --user --machine=U@.host"),
    (3, 2, "starts rootspeak-user agent", True),
], "«FIG» — Waking the desktop agent, or starting it", "Wake-up or start")

S5 = p("After the copy, " + c("wake_agent") + " makes the dialog appear on the desktop at once, without waiting "
       "for the agent's periodic check. If the user has no graphical session (or in test mode) it does "
       "nothing.", lead=True) + WAKE + ul([
    "The signal goes only to a <b>ready</b> agent: the PID written in " + c("/run/user/UID/rootspeak-agent.ready")
    + " (at most 64 bytes, without following links), which the agent writes after it has prepared to receive the "
    "signal (" + cap(12, 2) + ").",
    "The signal is sent from a child <b>with U's identity</b>, and only if " + c("/proc/PID/cmdline") + " is "
    "<b>exactly</b> " + c("LIBDIR/rootspeak-user") + " followed by " + c("agent") + ": it cannot reach other users' "
    "processes, nor a process of U that had inherited an old PID.",
    c("systemd-run") + " talks to the user's own bus, which the user can replace: its error output goes to "
    + c("/dev/null") + " (it could carry terminal sequences) and " + c("rspeak") + " waits for it at most 10 seconds, "
    "then kills it. The message is in the mailbox anyway.",
    "If there is no ready agent, " + c("systemd-run --user --machine=U@.host --collect --quiet") + " starts one "
    "in the systemd user manager, which already knows the graphical environment of the session. If an agent was "
    "starting, the new one finds the lock and exits; the one that was starting reads the mailbox anyway on its first "
    "round (scenario I8: dialog in about half a second).",
]) + note("the agent writes " + c("rootspeak-agent.ready") + " in " + c("$XDG_RUNTIME_DIR") + ", while " + c("rspeak send")
          + " looks for it in " + c("/run/user/UID") + ": they coincide in sessions started by logind, which is the "
          "supported case.")

RECOVER = seq([("rspeak send", "root", "navy"), ("sent/ID", "", "dark"), ("Mailbox U1", "", "blue"),
               ("Mailbox U2", "", "blue"), ("rspeak (later)", "any command", "light")], [
    (0, 1, "lock, incomplete, msg"),
    (0, 2, "copy, verify"),
    (0, 1, "delivery: U1"),
    ("sep", "interrupted: U2 has no copy".ljust(32)),
    (4, 1, "incomplete? lock free?"),
    (4, 2, "rechecks the copy"),
    (4, 3, "writes the copy"),
    (4, 1, "delivery: U2; removes incomplete"),
], "«FIG» — An interrupted send is completed by the next command", "Recovery", width=920)

S6 = p(c("recover") + " runs at the start of almost every command (" + cap(4, 1) + ") and repairs what an "
       "interrupted command left half done: sends, revocations, deletions. It is <b>idempotent</b>: repeating it "
       "changes nothing.", lead=True) + RECOVER + table(["Finds", "Condition", "Does"], [
    [c("sent/ID/incomplete"), "lock free, but " + c("msg") + " or " + c("recipients") + " missing or unreadable",
     "writes " + c("failed") + " with the date, removes " + c("incomplete") + ", event " + c("CANCELLED")
     + ", warning “message N was interrupted before being saved and has been cancelled”"],
    [c("sent/ID/incomplete"), "lock free, message revoked or expired", "removes the marker without delivering"],
    [c("sent/ID/incomplete"), "lock free, valid message", "for each recipient " + c("deliver_copy")
     + ", <b>including those already recorded</b>; for the new ones: line in " + c("delivery") + " with 0 terminals, "
     "event " + c("DELIVERED") + ", wake-up; if none is missing: " + c("syncfs") + ", " + c("fsync") + ", removes "
     + c("incomplete") + "; event " + c("RECOVERED") + " with the number of new ones"],
    [c("sent/ID/revoking"), "lock free", "removes the remaining copies (" + cap(9, 1) + ")"],
    [c("sent/.deleting-ID/"), "always", "completes the deletion (" + cap(9, 3) + ")"],
    ["any marker", "lock held", "nothing: it is a send in progress, not an interrupted send"],
], "«TAB» — What recovery repairs") + ul([
    "The lock tells a send <b>in progress</b> from an <b>interrupted</b> one: " + c("rspeak send") + " holds it for the "
    "whole delivery and the kernel releases it when the process dies, even with " + c("SIGKILL") + ". Without this "
    "rule recovery, started during a long send, delivered in parallel and recorded duplicates (found "
    "by the real-world suite; scenarios F3 and F5).",
    "Copies already recorded are checked again because, after a power failure, a " + c("delivery")
    + " line might be on disk while the copy is not (" + c("tests/engine.sh") + ", group 9).",
    "In the last recorded run on the test machine (scenario F3), an " + c("rspeak send") + " killed with "
    + c("SIGKILL") + " after 4 deliveries out of 68 was completed by the next command in less than a second.",
]) + warn("recovering a send in which some copy still cannot be written leaves " + c("incomplete")
          + " and warns: “message N still not delivered to K recipients (see rspeak status N)”. Every following "
          "command retries.")

S7 = p("A message's text and title come from an administrator but end up in the users' terminals: "
       "they must not be able to move the cursor, change the window title or write to the clipboard. "
       + c("clean_text") + " in " + c("src/text.c") + " removes, in three passes, everything a terminal could "
       "interpret as a command, and leaves only valid UTF-8.", lead=True) + table(["Pass", "Removed", "Example", "Why"], [
    ["1, per line", "CSI sequences: " + c("ESC [") + ", digits, " + c(";") + " or " + c("?") + ", a final character",
     c("ESC [ 31 m"), "colours, cursor movements, erasures"],
    ["1, per line", "OSC sequences: " + c("ESC ]") + " … " + c("BEL"), c("ESC ] 0 ; title BEL"),
     "window title, hyperlinks, clipboard"],
    ["2", "C0 control characters, except tab and newline; " + c("DEL"), c("0x01") + ", " + c("\\r") + ", "
     + c("0x7F"), "bell, carriage return, leftover lone escapes"],
    ["3", "C1 characters in UTF-8", c("C2 80") + " … " + c("C2 9F"), "some terminals interpret them as commands"],
    ["3", "every byte that is not valid UTF-8 (replaced with " + c("?") + "): stray bytes, overlong forms, "
     "surrogates, truncated sequences", c("9B") + ", " + c("C0 AF"), "a stray " + c("9B") + " is a command on some "
     "terminals"],
], "«TAB» — What clean_text removes, in order") + ul([
    "An OSC sequence without a final " + c("BEL") + " is not removed as a sequence: its " + c("ESC") + " disappears "
    "in pass 2 and the rest remains as harmless text (" + c("tests/unit-tests.c") + ").",
    "Valid UTF-8 text of 2, 3 and 4 bytes stays intact, including non-breaking spaces (" + c("C2 A0") + ").",
    "Pass 3 reads the text once, one whole character at a time, so removing a C1 cannot join two bytes into a new "
    "one (" + c("C2 C2 9B 9B") + " becomes " + c("??") + "). Cleaning a cleaned text changes nothing; the unit tests "
    "and the fuzzer check it.",
    c("clean_text") + " is applied to text and title before they are saved, to what " + c("rspeak") + " reads from the "
    "mailboxes (" + cap(10, 2) + "), to the lines of " + c("rspeak log") + " and to what the TUI shows of the commands "
    "it ran.",
    "On valid UTF-8 it gives the same result as the bash prototype (" + c("sed") + " and " + c("tr") + "): the two were compared on "
    "2000 random texts full of sequences and control characters before the prototype was removed. Scenario G2 "
    "checks that no " + c("ESC") + " reaches the terminal.",
])

CHAPTER = ("Sending and recovery", [
    ("Options and text", S1),
    ("The sending sequence", S2),
    ("Verified delivery", S3),
    ("Writing to the terminals", S4),
    ("Waking or starting the agent", S5),
    ("Recovery", S6),
    ("Cleaning the text", S7),
])
