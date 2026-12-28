/* Copyright (c) 2026 Nicola Fiorillo
 * SPDX-License-Identifier: GPL-2.0-or-later */

/* RootSpeak - Advanced Messaging System for Linux
 * Tests of the internals of the C version.
 *   unit-tests                    all the tests
 *   unit-tests clean              cleans stdin onto stdout (comparison with the prototype)
 *   unit-tests conf               values read from the configuration (RSPEAK_CONF, with RSPEAK_TEST=1) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "common.h"
#include "event.h"
#include "text.h"

static int tests, failed;

static void check(const char *what, bool ok)
{
	tests++;
	if (!ok) {
		failed++;
		printf("  NO   %s\n", what);
	}
}

static bool cleaned_equals(const char *in, size_t n, const char *expected)
{
	buf_t b = {0};
	bool ok;

	clean_text(in, n, &b);
	ok = strlen(expected) == b.n && !memcmp(b.s ? b.s : "", expected, b.n);
	if (!ok)
		printf("       clean_text: expected «%s», got «%s»\n", expected, b.s ? b.s : "");
	buf_free(&b);
	return ok;
}

static void test_cleaning(void)
{
	check("CSI removed", cleaned_equals("a\033[31mred\033[0m b", 15, "ared b"));
	check("OSC removed", cleaned_equals("x\033]0;title\007y", 12, "xy"));
	check("OSC without BEL: the text stays, ESC goes", cleaned_equals("x\033]0;t\ny", 8, "x]0;t\ny"));
	check("C0 removed except tab and newline", cleaned_equals("a\001\tb\n\rc\177", 8, "a\tb\nc"));
	check("C1 in UTF-8 removed", cleaned_equals("a\xc2\x85" "b\xc2\xa0", 6, "ab\xc2\xa0"));
	check("normal UTF-8 untouched", cleaned_equals("naïve café ünïcode", 22, "naïve café ünïcode"));
}

/* The output never has a C1 character (C2 80 … C2 9F), and cleaning it again
 * changes nothing. */
static bool clean_holds(const char *in, size_t n)
{
	buf_t a = {0}, b = {0};
	bool ok = true;

	clean_text(in, n, &a);
	clean_text(a.s ? a.s : "", a.n, &b);
	ok = a.n == b.n && !memcmp(a.s ? a.s : "", b.s ? b.s : "", a.n);
	for (size_t i = 0; i + 1 < a.n; i++)
		if ((unsigned char)a.s[i] == 0xc2 && (unsigned char)a.s[i + 1] <= 0x9f)
			ok = false;
	buf_free(&a);
	buf_free(&b);
	return ok;
}

#define CLEAN(in, expected) cleaned_equals(in, sizeof in - 1, expected)

static void test_utf8(void)
{
	/* bytes that meet in UTF-8 sequences and in escape sequences */
	static const unsigned char pool[] = {0xc2, 0x9b, 0x80, 0xa0, 0xbf, 0xc0, 0xe0, 0xed, 0xef, 0xf0, 0xf4, 0xf5,
					     0x8f, 0x90, 'a', ' ', '\n', 0x1b, '[', ']', 'm', 0x07, 0x7f};
	char s[24];
	unsigned r = 1;
	bool ok = true;

	check("valid UTF-8 of 2, 3 and 4 bytes untouched",
	      CLEAN("\xc3\xa9 \xe2\x82\xac \xf0\x9f\x98\x80", "\xc3\xa9 \xe2\x82\xac \xf0\x9f\x98\x80"));
	check("first and last characters of each length untouched",
	      CLEAN("\xc2\xa0\xdf\xbf\xe0\xa0\x80\xed\x9f\xbf\xee\x80\x80\xef\xbf\xbf\xf0\x90\x80\x80\xf4\x8f\xbf\xbf",
		    "\xc2\xa0\xdf\xbf\xe0\xa0\x80\xed\x9f\xbf\xee\x80\x80\xef\xbf\xbf\xf0\x90\x80\x80\xf4\x8f\xbf\xbf"));
	check("overlong forms replaced", CLEAN("\xc0\xaf|\xe0\x80\xaf|\xf0\x80\x80\xaf", "??|???|????"));
	check("surrogates replaced", CLEAN("\xed\xa0\x80|\xed\xbf\xbf", "???|???"));
	check("beyond U+10FFFF replaced", CLEAN("\xf4\x90\x80\x80|\xf5\x80", "????|??"));
	check("truncated sequences replaced", CLEAN("\xe2\x82x\xf0\x9f\x98|a\xc3", "??x???|a?"));
	check("a lone C1 byte replaced", CLEAN("a\x9b" "31mb", "a?31mb"));
	check("removing a C1 does not build another one", CLEAN("\xc2\xc2\x9b\x9b" "31m", "??31m"));
	for (int i = 0; i < 20000; i++) {
		size_t n = (size_t)i % sizeof s;

		for (size_t k = 0; k < n; k++) {
			r = r * 1103515245u + 12345u;
			s[k] = (char)pool[(r >> 16) % sizeof pool];
		}
		ok = ok && clean_holds(s, n);
	}
	check("cleaning twice changes nothing and no C1 comes out", ok);
}

static bool channel_shown(const char *channel, const char *expected)
{
	buf_t b = {0};
	bool ok;

	channel_text(channel, &b);
	ok = !strcmp(b.s ? b.s : "", expected);
	if (!ok)
		printf("       channel_text: expected «%s», got «%s»\n", expected, b.s ? b.s : "");
	buf_free(&b);
	return ok;
}

static void test_log_fields(void)
{
	static const char *const own[] = {"", "desktop", "terminal", "terminal pts/12", "terminal tty1"};
	static const char *const forged[] = {"desktop all good", "desktop\xc2\x9b" "31m", "terminal pts/1) confirmed",
					     "terminal \033[31m", "terminal ", "terminalx",
					     "terminal pts/1234567890123456789012345678901234"};
	static const char forged_line[] = "fake\n2026-12-28 10:00:00    user\r\n\tbob";
	char *s;
	bool ok = true;

	for (size_t i = 0; i < sizeof own / sizeof own[0]; i++)
		ok = channel_shown(own[i], own[i]) && ok;
	check("channel: what RootSpeak writes is shown", ok);
	ok = true;
	for (size_t i = 0; i < sizeof forged / sizeof forged[0]; i++)
		ok = channel_shown(forged[i], "?") && ok;
	check("channel: anything else is «?»", ok);
	s = one_line("x\001 \001 \001 \001y", 9);
	check("journal value: no run of spaces left by removed characters", !strcmp(s, "x y"));
	free(s);
	s = one_line(forged_line, strlen(forged_line));
	check("a journal value stays on one line, without runs of spaces",
	      !strcmp(s, "fake 2026-12-28 10:00:00 user bob"));
	free(s);
}

static void test_message(void)
{
	const char t[] = "format: 1\nid: 12\nfrom: root\ndate: 1700000000\ntitle: Test\nexpires: 1700000100\n\nline 1\n\nline 3\n";
	msg_t m;
	buf_t b = {0};

	check("message read", msg_from_text(t, sizeof t - 1, &m) == 0 && m.id == 12 && !strcmp(m.from, "root") &&
					     m.date == 1700000000 && !strcmp(m.title, "Test") && m.expires == 1700000100 &&
					     !strcmp(m.body, "line 1\n\nline 3\n"));
	msg_format(&m, &b);
	check("message written back the same", b.n == sizeof t - 1 && !memcmp(b.s, t, b.n));
	check("expired after the expiry", msg_expired(&m, 1700000100) && !msg_expired(&m, 1700000099));
	msg_free(&m);
	buf_free(&b);
	check("without a date: refused", msg_from_text("id: 1\n\ntext!", 13, &m) < 0);
}

static void test_conf(void)
{
	conf_t c;

	conf_from_text("RSPEAK_REMIND_MINUTES=45 # minutes\n  RSPEAK_AGENT_POLL = 20  \n", &c);
	check("configuration: comments and spaces", c.remind_minutes == 45 && c.agent_poll == 20);
	conf_from_text("RSPEAK_REMIND_MINUTES=$(rm -rf /)\nRSPEAK_AGENT_POLL=0\nOTHER=5\n", &c);
	check("configuration: invalid values ignored", c.remind_minutes == 30 && c.agent_poll == 60);
	conf_from_text("RSPEAK_REMIND_MINUTES=1234567\nRSPEAK_AGENT_POLL=-5\n", &c);
	check("configuration: too many digits and negative values ignored", c.remind_minutes == 30 && c.agent_poll == 60);
}

static void test_events(void)
{
	buf_t b = {0};

	event_text("CONFIRMED", 3, "mario", "terminal pts/2", "", "", &b);
	check("event text", !strcmp(b.s, "user mario: confirmed reading message 3 (terminal pts/2)"));
	buf_clear(&b);
	check("unknown event", !event_text("UNKNOWN", 1, "", "", "", "", &b));
	buf_free(&b);
}

int main(int argc, char **argv)
{
	rspeak_init("unit-tests");
	if (argc > 1 && !strcmp(argv[1], "clean")) {
		buf_t in = {0}, out = {0};

		read_fd(0, (size_t)1 << 26, &in);
		clean_text(in.s ? in.s : "", in.n, &out);
		write_all(1, out.s ? out.s : "", out.n);
		return 0;
	}
	if (argc == 2 && !strcmp(argv[1], "conf")) {
		conf_t c;

		conf_read(&c);
		printf("%ld %ld\n", c.remind_minutes, c.agent_poll);
		return 0;
	}
	test_cleaning();
	test_utf8();
	test_log_fields();
	test_message();
	test_conf();
	test_events();
	if (failed) {
		printf("FAILED: %d of %d\n", failed, tests);
		return 1;
	}
	printf("OK: %d tests\n", tests);
	return 0;
}
