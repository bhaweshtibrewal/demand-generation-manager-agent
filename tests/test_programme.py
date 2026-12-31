import datetime as dt
import importlib.util
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "skills/demand-generation-manager-agent/scripts/programme.py"
spec = importlib.util.spec_from_file_location("programme", P)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)

PARAMS = {
    "stages": ["viewed", "submitted", "quoted", "cancelled"],
    "late_stages": ["quoted"],
    "active_cutoff_days": 40,
    "interested_stale_days": 6,
    "stuck_days": 9,
    "read_no_reply_min": 2,
    "future_need_days": 19,
    "future_nudge_template": "nudge-a",
    "never_reached_days": 27,
    "quiet_days": 50,
    "internal_domains": ["example.org"],
    "credit_window_days": 12,
}


def person(pid, email=None, basis="consent"):
    return {"person_id": pid, "email": email or pid + "@example.com", "audience": "small", "lawful_basis": basis}


def ev(pid, event, date):
    return {"person_id": pid, "event": event, "date": date}


def send(pid, date, template="t1", status="read", channel="email"):
    return {"person_id": pid, "date": date, "template": template, "status": status, "channel": channel}


def rep(pid, date, cls):
    return {"person_id": pid, "date": date, "class": cls}


def lists(people, events=(), sends=(), replies=(), supp=(), today="2027-03-31"):
    return pg.build_lists(list(people), list(events), list(sends), list(replies),
                          [{"value": v} for v in supp], PARAMS, dt.date.fromisoformat(today))


def test_head_is_decided_on_send_date_not_today():
    rows = pg.segment([ev("a", "submitted", "2027-02-10"), ev("a", "purchased", "2027-03-01")],
                      [send("a", "2027-02-01"), send("a", "2027-02-15"), send("a", "2027-03-05")], PARAMS)
    assert [r["head"] for r in rows] == ["cold", "funnel", "existing"]
    assert rows[1]["detail"] == "submitted" and rows[2]["detail"] == "active"


def test_missing_parameter_stops_the_run():
    try:
        pg.segment([], [], {"stages": []})
    except pg.ParamError as exc:
        assert "active_cutoff_days" in str(exc)
    else:
        raise AssertionError("expected ParamError")


def test_suppressed_person_never_appears_on_any_list():
    people = [person("a"), person("b", "b" + "@" + "blocked.example.net")]
    events = [ev("a", "quoted", "2027-03-01"), ev("b", "quoted", "2027-03-01")]
    out, counts = lists(people, events, supp=["a", "@blocked.example.net"])
    assert counts["suppressed"] == 2
    assert all(not rows for rows in out.values())


def test_stop_reply_joins_suppression():
    out, counts = lists([person("a")], [ev("a", "quoted", "2027-03-01")], replies=[rep("a", "2027-03-02", "stop")])
    assert counts["suppressed"] == 1 and not out["stuck_late_stage"]


def test_no_lawful_basis_goes_to_needs_basis_only():
    out, _ = lists([person("a", basis="")], [ev("a", "quoted", "2027-03-01")])
    assert [p["person_id"] for p in out["needs_basis"]] == ["a"] and not out["stuck_late_stage"]


def test_internal_addresses_are_left_out():
    _, counts = lists([person("a", "a" + "@" + "example.org")])
    assert counts["internal"] == 1


def test_not_interested_hold_excludes_from_other_lists():
    out, _ = lists([person("a")], [ev("a", "quoted", "2027-03-01")],
                   replies=[rep("a", "2027-03-05", "not_interested")])
    assert out["not_interested_hold"] and not out["stuck_late_stage"]


def test_stuck_and_never_messaged():
    out, _ = lists([person("a")], [ev("a", "quoted", "2027-03-10")])
    assert out["stuck_late_stage"] and out["open_never_messaged"]


def test_future_need_keep_rule():
    people = [person("j"), person("n"), person("b")]
    events = [ev("j", "viewed", "2027-01-05"), ev("b", "viewed", "2027-01-05"), ev("b", "purchased", "2027-02-20")]
    replies = [rep(p, "2027-02-01", "future_need") for p in ("j", "n", "b")]
    out, _ = lists(people, events, replies=replies)
    assert [p["person_id"] for p in out["future_need_nudge"]] == ["j"]


def test_future_need_nudged_once_only():
    out, _ = lists([person("j")], [ev("j", "viewed", "2027-01-05")],
                   sends=[send("j", "2027-03-01", template="nudge-a")],
                   replies=[rep("j", "2027-02-01", "future_need")])
    assert not out["future_need_nudge"]


def test_credit_window_first_message_one_outcome():
    events = [ev("a", "submitted", "2027-01-01"), ev("a", "purchased", "2027-01-20"),
              ev("a", "purchased", "2027-01-21")]
    sends = [send("a", "2027-01-05", "t1"), send("a", "2027-01-10", "t2"), send("a", "2027-01-15", "t3")]
    rows, organic = pg.credit(events, sends, PARAMS)
    funnel = [r for r in rows if r["head"] == "funnel"]
    assert len(funnel) == 1 and funnel[0]["credited_message_no"] == 2 and funnel[0]["credited_template"] == "t2"
    assert organic == 0


def test_same_day_outcome_not_credited_to_date_only_send():
    rows, _ = pg.credit([ev("a", "purchased", "2027-01-05")], [send("a", "2027-01-05")], PARAMS)
    assert rows[0]["credited_message_no"] == ""


def test_outcome_outside_window_not_credited():
    rows, _ = pg.credit([ev("a", "viewed", "2027-01-01"), ev("a", "purchased", "2027-02-20")],
                        [send("a", "2027-01-03")], PARAMS)
    assert rows[0]["credited_message_no"] == ""


def test_one_purchase_credited_once_across_journeys():
    events = [ev("a", "viewed", "2027-01-01"), ev("a", "submitted", "2027-01-04"), ev("a", "purchased", "2027-01-08")]
    sends = [send("a", "2027-01-02", "v1"), send("a", "2027-01-05", "s1")]
    rows, _ = pg.credit(events, sends, PARAMS)
    won = [r for r in rows if r["credited_message_no"] != ""]
    assert len(won) == 1 and won[0]["credited_template"] == "v1"


def test_credited_purchase_is_not_also_organic():
    events = [ev("a", "viewed", "2027-01-01"), ev("a", "purchased", "2027-01-08")]
    sends = [send("a", "2027-01-02", "v1"), send("a", "2027-01-10", "e1")]
    rows, organic = pg.credit(events, sends, PARAMS)
    assert organic == 0 and sum(r["credited_message_no"] != "" for r in rows) == 1


def test_outcome_before_first_send_is_organic():
    rows, organic = pg.credit([ev("a", "purchased", "2027-01-01")], [send("a", "2027-01-05")], PARAMS)
    assert organic == 1 and rows[0]["credited_message_no"] == ""


# Mistakes found on 2026-12-31: a list or a word that was not read gave message lists as if all was well.
import contextlib
import csv
import io
import json
import tempfile


def cli(argv, **files):
    """Run in a fresh folder. files: name=text or bytes. Returns (code, stdout, stderr, folder)."""
    tmp = pathlib.Path(tempfile.mkdtemp())
    for name, body in files.items():
        (tmp / name).write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = pg.main(["--profile", str(tmp / "none.md")] + [str(tmp / x[1:]) if x.startswith("=") else x for x in argv])
    return code, out.getvalue(), err.getvalue(), tmp


def sheet(*rows):
    fh = io.StringIO()
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    return fh.getvalue()


def lists_cli(supp, **files):
    base = dict(pe=sheet(person("a"), person("z")), e=sheet(ev("a", "Quoted", "2027-01-01"), ev("z", "quoted", "2027-01-01")),
                s=sheet(send("a", "2027-01-02"), send("z", "2027-01-02")), r=sheet(rep("z", "2027-01-03", "other")),
                x=supp, p=json.dumps(PARAMS))
    base.update(files)
    argv = ["lists", "--people", "=pe", "--events", "=e", "--sends", "=s", "--replies", "=r", "--suppression", "=x",
            "--params", "=p", "--today", "2027-03-31", "--out", "=out"]
    code, out, err, tmp = cli(argv, **base)
    f = tmp / "out/stuck_late_stage.csv"
    return code, [r["person_id"] for r in csv.DictReader(open(f, encoding="utf-8"))] if f.exists() else None, out + err


WHO = "A@" + "Example.com"


def test_suppression_list_is_read_however_it_was_saved():
    for body in (("﻿value\r\n" + WHO + "\r\n").encode(), ("value\r\n" + WHO + "\r\n").encode("utf-16"),
                 "Email\n%s\n" % WHO, "e-mail;why\n%s;asked\n" % WHO, WHO + "\n", "value\n A \n", "person_id,email\nA,\n",
                 "address\nSam <%s>\n" % WHO):
        code, stuck, said = lists_cli(body)
        assert code == 0 and stuck == ["z"] and "removed suppressed: 1" in said, (body, said)


def test_suppression_domain_without_the_at_sign():
    code, stuck, said = lists_cli("value\nexample.com\n")
    assert code == 0 and stuck == [] and "removed suppressed: 2" in said


def test_suppression_list_that_cannot_be_read_stops_the_run():
    for body in ("", "value\n", "contact\nsam\n", "email\nsam smith\n", "email,note\n,asked to stop\n"):
        code, stuck, said = lists_cli(body)
        assert code == 2 and stuck is None and "suppression list" in said, (body, said)


def test_a_suppression_entry_that_matches_nobody_is_named():
    code, _, said = lists_cli("value\nsam smith\n")
    assert code == 0 and "sam smith" in said


def test_stop_is_read_in_any_case_and_an_unknown_class_stops():
    for word in ("STOP", "Stop ", "stop"):
        code, stuck, said = lists_cli("@nobody.invalid\n", r=sheet(rep("a", "2027-01-03", word)))
        assert code == 0 and stuck == ["z"], (word, said)
    code, stuck, said = lists_cli("@nobody.invalid\n", r=sheet(rep("a", "2027-01-03", "unsubscribe")))
    assert code == 2 and stuck is None and "unsubscribe" in said


def test_a_stop_covers_the_same_email_under_another_id():
    got, counts = lists([person("a", "sam@" + "example.net"), person("b", "Sam@" + "example.net")],
                        [ev("b", "quoted", "2027-01-01")], [], [rep("a", "2027-01-02", "stop")])
    assert counts["suppressed"] == 2 and not any(got.values())


def test_status_and_stage_are_read_in_any_case_and_unknown_status_stops():
    got, _ = lists([person("a")], [ev("a", "Quoted", "2027-01-01")], [send("a", "2027-01-02", status="Failed")])
    assert [p["person_id"] for p in got["all_failed"]] == ["a"] and got["stuck_late_stage"]
    code, stuck, said = lists_cli("@nobody.invalid\n", s=sheet(send("a", "2027-01-02", status="Bounced")))
    assert code == 2 and stuck is None and "Bounced" in said


def test_an_event_that_is_in_no_list_is_named():
    code, _, said = lists_cli("@nobody.invalid\n", e=sheet(ev("a", "Demo", "2027-01-01")))
    assert code == 0 and "Demo (1)" in said


def test_basis_of_none_is_no_basis():
    got, _ = lists([person("a", basis="None"), person("b", basis="unknown")])
    assert len(got["needs_basis"]) == 2


def test_same_day_outcome_is_named():
    code, out, _, _ = cli(["credit", "--events", "=e", "--sends", "=s", "--params", "=p"], p=json.dumps(PARAMS),
                          e=sheet(ev("a", "purchased", "2027-01-05")), s=sheet(send("a", "2027-01-05")))
    assert code == 0 and "order unknown, not credited to that send: 1" in out
    code, out, _, _ = cli(["credit", "--events", "=e", "--sends", "=s", "--params", "=p"], p=json.dumps(PARAMS),
                          e=sheet(ev("a", "purchased", "2027-01-05T12:00")), s=sheet(send("a", "2027-01-05T09:00")))
    assert code == 0 and "order unknown" not in out and "100.0%" in out


def test_bad_input_is_one_line_and_exit_2():
    ok = dict(p=json.dumps(PARAMS), e=sheet(ev("a", "purchased", "2027-01-05")), s=sheet(send("a", "2027-01-05")))
    argv = ["credit", "--events", "=e", "--sends", "=s", "--params", "=p"]
    for change, word in ((dict(e=sheet(ev("a", "purchased", "01/01/2026"))), "line 2: date '01/01/2026'"),
                         (dict(s="person_id,date,template\n"), "no rows"), (dict(e="who,event,date\n"), "person_id"),
                         (dict(p="{"), "could not be read"), (dict(e=sheet(ev("a", "purchased", "2027-01-05")) + "a,b,2027-01-05,x\n"), "more cells"),
                         (dict(p=json.dumps(dict(PARAMS, stages="viewed"))), "list of names")):
        code, out, err, _ = cli(argv, **dict(ok, **change))
        assert code == 2 and out == "" and word in err and "Traceback" not in err, (change, err)
    assert cli(["credit", "--params", "=p"], **ok)[0] == 2
    assert cli(["credit", "--events", "=nope", "--sends", "=s", "--params", "=p"], **ok)[0] == 2


def test_missing_outcome_and_missing_replies_are_said():
    code, _, err, _ = cli(["credit", "--events", "=e", "--sends", "=s", "--params", "=p", "--outcome", "signed"],
                          p=json.dumps(PARAMS), e=sheet(ev("a", "purchased", "2027-01-05")), s=sheet(send("a", "2027-01-05")))
    assert code == 0 and "no event named 'signed'" in err
    code, _, err, _ = cli(["lists", "--people", "=pe", "--suppression", "=x", "--params", "=p", "--today", "2027-03-31",
                           "--out", "=out"], pe=sheet(person("a")), x="@nobody.invalid\n", p=json.dumps(PARAMS))
    assert code == 0 and "stop replies were not checked" in err


def test_a_late_stage_that_is_no_stage_stops():
    try:
        pg.build_lists([], [], [], [], [], dict(PARAMS, late_stages=["quote"]), dt.date(2027, 3, 31))
    except pg.ParamError as exc:
        assert "quote" in str(exc)
    else:
        raise AssertionError("expected ParamError")


# From an independent review on 31 December 2026: Name <address> in the people file was not found on the suppression list.
def test_an_email_with_a_name_around_it_is_still_suppressed():
    ann, bob = "ann" + "@x.example", "bob" + "@x.example"
    events = sheet(ev("1", "quoted", "2027-01-01"), ev("2", "quoted", "2027-01-01"), ev("3", "quoted", "2027-01-01"))
    for cell in ("Ann <%s>" % ann, "Ann <%s>" % ann.upper(), "%s; ann%sy.example" % (ann, chr(64)), "mailto:" + ann):
        people = sheet(person("1", email=cell), person("2", email=bob), person("3", email="cy" + "@z.example"))
        code, stuck, said = lists_cli("value\n%s\n%s\n" % (ann, bob), pe=people, e=events, s=sheet(send("3", "2027-01-02")), r=sheet(rep("3", "2027-01-03", "other")))
        assert code == 0 and stuck == ["3"] and "removed suppressed: 2" in said, (cell, stuck, said)
    assert pg.is_internal("Eva <eva" + "@corp.example>", {"internal_domains": ["corp.example"]})


def test_a_filled_email_cell_without_an_email_stops_the_run():
    code, stuck, said = lists_cli("value\n" + chr(64) + "nobody.invalid\n", pe=sheet(person("a", email="ann at x.example"), person("z")))
    assert code == 2 and stuck is None and "is not an email" in said


def test_lists_of_an_earlier_run_are_never_overwritten():
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "stuck_late_stage.csv").write_text("my notes", encoding="utf-8")
    files = dict(pe=sheet(person("a")), x="@nobody.invalid\n", p=json.dumps(PARAMS))
    argv = ["lists", "--people", "=pe", "--suppression", "=x", "--params", "=p", "--today", "2027-03-31", "--out"]
    code, _, err, _ = cli(argv + [str(tmp)], **files)
    assert code == 2 and "Give a new folder" in err and (tmp / "stuck_late_stage.csv").read_text() == "my notes"
    assert sorted(p.name for p in tmp.iterdir()) == ["stuck_late_stage.csv"]
    assert cli(argv + [str(tmp / "new")], **files)[0] == 0 and (tmp / "new/counts.txt").is_file()
