from email.message import EmailMessage
from pathlib import Path

import pytest

from opportunity_scanner.order_intake_email import intake_email, parse_email_order

CATALOG = {
    "SKU-A": {"price": "12.50", "inventory": 100},
    "SKU-B": {"price": "9.00", "inventory": 5},
}

FIXTURES = Path(__file__).resolve().parent.parent / "examples" / "order_intake"


def test_clean_email_is_ready_for_draft():
    result = intake_email(FIXTURES / "email_clean.txt", CATALOG)
    assert result["status"] == "ready_for_draft"
    assert result["exceptions"] == []
    assert result["order_total"] == "143.00"
    assert [line["sku"] for line in result["normalized_lines"]] == ["SKU-A", "SKU-B"]


def test_clean_eml_parses_text_body():
    result = intake_email(FIXTURES / "email_clean.eml", CATALOG)
    assert result["status"] == "ready_for_draft"
    assert result["order_total"] == "143.00"


def test_bad_email_quarantines_without_draft():
    result = intake_email(FIXTURES / "email_bad.txt", CATALOG)
    assert result["status"] == "needs_review"
    codes = {item["code"] for item in result["exceptions"]}
    assert "unparseable_line" in codes
    assert "missing_currency" in codes
    # The one clean line is still identified, but nothing is draftable.
    assert result["normalized_lines"] != []


def test_instruction_lines_are_not_silently_dropped():
    order, parse_exceptions = parse_email_order(
        "PO: PO-9\nCustomer: C\nCurrency: USD\nPlease expedite this order\n"
    )
    assert [item.code for item in parse_exceptions] == [
        "unparseable_line",
        "no_order_lines_parsed",
    ]
    assert order["lines"] == []


def test_html_only_email_quarantines():
    raw = (
        "From: buyer@example.com\n"
        "To: orders@example.com\n"
        "Subject: order\n"
        'Content-Type: text/html; charset="utf-8"\n'
        "\n"
        "<p>PO: PO-9</p>\n"
    )
    path = FIXTURES / "_tmp_html_only.eml"
    try:
        path.write_text(raw, encoding="utf-8")
        result = intake_email(path, CATALOG)
    finally:
        path.unlink(missing_ok=True)
    assert result["status"] == "needs_review"
    assert {item["code"] for item in result["exceptions"]} >= {"no_text_body"}


def test_attachment_is_not_an_email_body(tmp_path):
    message = EmailMessage()
    message.add_attachment(
        (FIXTURES / "email_clean.txt").read_text(encoding="utf-8"),
        subtype="plain",
        filename="order.txt",
    )
    path = tmp_path / "attachment.eml"
    path.write_bytes(message.as_bytes())
    result = intake_email(path, CATALOG)
    assert result["status"] == "needs_review"
    assert "no_text_body" in {item["code"] for item in result["exceptions"]}
    assert result["normalized_lines"] == []


@pytest.mark.parametrize(
    "extra, code",
    [
        ("Thanks, please expedite", "unparseable_line"),
        ("Currency: EUR", "conflicting_header"),
    ],
)
def test_ambiguous_order_text_is_quarantined(tmp_path, extra, code):
    path = tmp_path / "order.txt"
    clean = (FIXTURES / "email_clean.txt").read_text(encoding="utf-8")
    path.write_text(f"{clean}\n{extra}\n", encoding="utf-8")
    result = intake_email(path, CATALOG)
    assert result["status"] == "needs_review"
    assert [item["code"] for item in result["exceptions"]] == [code]


def test_repeated_equivalent_currency_keeps_original_header():
    order, exceptions = parse_email_order(
        "PO: PO-9\nCustomer: C\nCurrency: usd\nCurrency: USD\nSKU-A x 1 @ 12.50\n"
    )
    assert not exceptions
    assert order["currency"] == "usd"


def test_invalid_eml_charset_bytes_do_not_change_customer_id(tmp_path):
    path = tmp_path / "order.eml"
    clean = (FIXTURES / "email_clean.eml").read_bytes()
    path.write_bytes(clean.replace(b"CUST-42", b"CUST-\xff42"))
    result = intake_email(path, CATALOG)
    assert result["status"] == "needs_review"
    assert "unreadable_email" in {item["code"] for item in result["exceptions"]}
    assert result["customer_id"] is None
    assert not result["normalized_lines"]


def test_valid_utf8_customer_id_is_preserved(tmp_path):
    path = tmp_path / "order.eml"
    clean = (FIXTURES / "email_clean.eml").read_text(encoding="utf-8")
    path.write_text(clean.replace("CUST-42", "고객-42"), encoding="utf-8")
    result = intake_email(path, CATALOG)
    assert result["status"] == "ready_for_draft"
    assert result["customer_id"] == "고객-42"


def test_missing_email_is_quarantined(tmp_path):
    result = intake_email(tmp_path / "missing.eml", CATALOG)
    assert result["status"] == "needs_review"
    assert "unreadable_email" in {item["code"] for item in result["exceptions"]}
    assert not result["normalized_lines"]
