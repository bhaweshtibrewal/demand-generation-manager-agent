"""today.py: one messy table in, at most ten people out, nobody lost without a word. Plain asserts, invented people.
A ~ in a table below stands for the @ of a mail address."""
import contextlib
import importlib.util
import io
import pathlib
import re
import tempfile

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills" / "demand-generation-manager-agent" / "scripts"
spec = importlib.util.spec_from_file_location("today", SCRIPTS / "today.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
HEAD = "Name,Email,Last contact,Last reply,Stage,Come back on,Opt out,Value,Note\n"


def run(text, *more, stop=None, encoding="utf-8"):
    """(exit code, stdout, stderr) for a table given as text."""
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp, "leads.csv")
        f.write_bytes(text.replace("~", "@").encode(encoding))
        argv = [str(f), "--today", "2026-12-31", *more]
        if stop is not None:
            s = pathlib.Path(tmp, "stop.csv")
            s.write_bytes(stop.replace(b"~", b"@"))
            argv += ["--stop-list", str(s)]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = T.main(argv)
        return rc, out.getvalue(), err.getvalue()


def test_sample_adds_up_and_owed_answers_come_first():
    rc, out, _ = run((SCRIPTS / "sample-leads.csv").read_text(encoding="utf-8"))
    assert rc == 0 and " 1. Mira Holt (row 2): you owe an answer: they wrote 7 days ago" in out, out
    assert "Lea Brandt" not in out and "Kim Larsen" in out
    due = int(re.search(r"THESE (\d+)", out)[1])
    away = sum(int(n) for n in re.findall(r"^ +(\d+)  ", out, re.M))
    hand = out.count("Not in the list")
    assert (due, away, hand) == (7, 5, 1) and "14 rows, 13 people" in out, out


def test_empty_file_and_header_only_stop():
    assert run("")[0] == 2 and "is empty" in run("")[2]
    rc, out, err = run(HEAD)
    assert rc == 2 and "no row" in err and out == ""


def test_one_row():
    rc, out, _ = run(HEAD + "Ada,ada~example.com,2026-12-20,,price,,,,\n")
    assert rc == 0 and "THESE 1 TODAY" in out and "Message 4" in out, out


def test_comma_and_quote_in_a_field_and_thousands():
    rc, out, _ = run(HEAD + '"Holt, ""Mia""",m~example.com,2026-12-20,,price,,,"1,234.50","a, b"\n'
                     "Big,b~example.com,2026-12-20,,price,,,1.300,\n")
    assert rc == 0 and out.index("Big") < out.index('Holt, "Mia"'), out
    assert [T.number(x) for x in ("1,234.50", "1.234,50", "EUR 900", "5k", "1,234")] == [1234.5, 1234.5, 900, 5000, 1234]


def test_dates_are_never_guessed():
    row = HEAD + "Ada,a~example.com,%s,,price,,,,\n"
    rc, _, err = run(row % "03/04/2026")
    assert rc == 2 and "--dates dmy or --dates mdy" in err
    assert run(row % "03/04/2026", "--dates", "dmy")[0] == 0
    assert "silent for 6 days" in run(row % "12/25/2026")[1]
    for same in ("25.12.2026", "25/12/26", "25 Dec 2026", "Dec 25 2026",
                 "25. Dezember 2026", "25 de diciembre de 2026",
                 "46381", "2026-12-25" + " 09:30"):
        assert "silent for 6 days" in run(row % ('"%s"' % same))[1], same
    rc, _, err = run(HEAD + "A,a~example.com,25/12/2026,,,,,,\nB,b~example.com,12/25/2026,,,,,,\n")
    assert rc == 2 and "day first" in err
    rc, _, err = run(row % "last week")
    assert rc == 2 and "not one date" in err
    out = run(row % "2027-05-01" + "B,b~example.com,2026-12-20,,price,,,,\n")[1]
    assert "in the future" in out and "THESE 1 TODAY" in out


def test_missing_column_names_the_found_ones():
    rc, _, err = run("Name,Zuletzt\nAda,2026-12-20\n")
    assert rc == 2 and "Zuletzt" in err and "--map" in err
    rc, out, _ = run("Name,Zuletzt\nAda,2026-12-20\n", "--map", "last contact=Zuletzt")
    assert rc == 0 and "I cannot see who waits" in out and "Nobody checked who said stop" in out


def test_other_languages_semicolon_title_row_and_utf16():
    t = "Meine Liste;;;\nKunde;Letzter Kontakt;Letzte Antwort;Status\nAda;01.12.2026;02.12.2026;Angebot\nBo;20.12.2026;;Angebot\n"
    for enc in ("utf-8-sig", "utf-16"):
        rc, out, err = run(t, encoding=enc)
        assert rc == 0 and "Ada (row 3): you owe an answer" in out and "Bo (row 4): has your price" in out, out + err


def test_stop_is_kept_everywhere():
    row = HEAD + "Ada,Ada~Example.com,2026-12-01,2026-12-20,price,,%s,,%s\n"
    for flag, note in (("X", ""), ("Yes", ""), ("since May", ""), ("", "Please UNSUBSCRIBE me"), ("", "will nicht: abgemeldet")):
        out = run(row % (flag, note))[1]
        assert "NOBODY" in out and "1  said stop" in out, (flag, note, out)
    for s in (b"\xef\xbb\xbfemail\r\nADA~example.com\r\n", "E-Mail\nada~example.com\n".encode("utf-16"), b"~example.com\n"):
        assert "NOBODY" in run(row % ("no", ""), stop=s)[1], s
    assert run(row % ("", ""), stop=b"")[0] == 2
    assert run("Name,Last contact\nAda,2026-12-01\n", stop=b"ada~example.com\n")[0] == 2
    assert "NOBODY" in run(row % ("", "basta ya"), "--stop-words", "basta")[1]


def test_same_person_twice_keeps_the_stop_and_the_sale():
    out = run(HEAD + "Ada,a~example.com,2026-12-20,,price,,x,,\nAda,a~example.com,2026-12-21,,price,,,,\n")[1]
    assert "NOBODY" in out and "same person" in out
    out = run(HEAD + "Ada,a~example.com,2026-12-01,,won,,,,\nAda,a~example.com,2026-12-15,,price,,,,\n")[1]
    assert "1  customers" in out and "NOBODY" in out


def test_unknown_stage_and_long_list_are_said():
    rows = "".join("P%d,p%d~example.com,2026-12-10,,warmish,,,,\n" % (i, i) for i in range(12))
    out = run(HEAD + rows)[1]
    assert 'stage "warmish" (12)' in out and "THESE 10 TODAY" in out and "2 more are due" in out
    assert "Message 4" in run(HEAD + rows, "--stage", "warmish=price")[1]
    assert "P1 " not in run(HEAD + rows, "--rows-only")[1]


def test_bad_flags_stop():
    ok = HEAD + "Ada,a~example.com,2026-12-20,,price,,,,\n"
    for bad in (("--rule", "price=soon"), ("--stage", "x=hot"), ("--map", "name=Nope"), ("--map", "shoe=Name"), ("--today", "31.12.2026")):
        assert run(ok, *bad)[0] == 2, bad
    assert T.main(["/nonexistent/leads.csv"]) == 2


if __name__ == "__main__":
    for name in sorted(n for n in dir() if n.startswith("test_")):
        globals()[name]()
    print("ok")


# A blind reader of 2026-12-31: a column "Next step" with today's date was not used and nothing said so. The person was "let go".
def test_a_dated_next_step_column_is_used():
    for name in ("Next step", "Next action", "Follow-up date?"):
        head = "Name,Last contact,Stage,%s\n" % name
        rc, out, _ = run(head + "Ada,2026-09-01,lead,2026-12-31\nBo,2026-09-01,lead,2027-02-01\nCy,2026-12-01,contact,\n")
        assert rc == 0 and "1. Ada (row 2): your own date to come back was 2026-12-31" in out, out
        assert "1  you agreed a later date" in out and "let go" not in out and "is not a word I know" not in out, out
        assert "next date = %s" % name in out, out


def test_a_next_step_in_words_stays_out_and_a_word_between_dates_is_named():
    rc, out, _ = run("Name,Last contact,Next step\nAda,2026-12-01,send the quote\nBo,2026-12-01,call\n")
    assert rc == 0 and "next date" not in out.split("WRITE")[0] and "THESE 2" in out, out
    rc, out, _ = run("Name,Last contact,Next step\nAda,2026-12-01,2026-12-31\nBo,2026-12-01,2026-12-30\nCy,2026-12-01,call\n")
    assert rc == 0 and '"call" in Next step is not a date' in out, out


def test_another_column_with_dates_ahead_is_named():
    text = "Name,Last contact,Call on,Created\nAda,2026-09-01,2026-12-31,2026-01-01\nBo,2026-12-01,2027-01-05,2026-01-02\n"
    rc, out, _ = run(text)
    assert rc == 0 and 'column "Call on" holds dates from today on and I do not use it. Tell me: --map "next date=Call on"' in out, out
    assert "Created" not in out and "let go" not in out and "row 2: has a date ahead in Call on" in out, out
    rc, out, _ = run(text, "--map", "next date=Call on")
    assert "1. Ada" in out and "I do not use it" not in out, out


def test_an_email_with_a_name_around_it_is_found_on_the_stop_list():
    text = "Name,Email,Last contact\nAnn,Ann <Ann~x.example>,2026-12-01\nBob,bob~z.example,2026-12-01\n"
    for entry in (b"ann~x.example\n", b"~x.example\n"):
        out = run(text, stop=entry)[1]
        assert "1  said stop" in out and "Bob" in out and "Ann" not in out.split("said stop")[0], out
