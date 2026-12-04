import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_find_order_returns_a_dictionary(tmp_path):
    db_file = make_db(tmp_path)
    order = database.find_order(db_file, "B401")
    assert order["status"] == "ordered"
    assert order["pickup_desk"] == "North Desk"


def test_approve_changes_the_pickup_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "B401", "cancel")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_order(db_file, "B401")["status"] == "ordered"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "cancelled", "orders": 1},
        {"status": "ordered", "orders": 2},
        {"status": "picked up", "orders": 1},
        {"status": "ready for pickup", "orders": 1},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Intro to Accounting", 15)
    assert database.find_textbook(db_file, "Intro to Accounting")["stock"] == 15


def test_restock_only_changes_one(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Business Statistics", 10)
    assert database.find_textbook(db_file, "Business Statistics")["stock"] == 10
    assert database.find_textbook(db_file, "Intro to Accounting")["stock"] == 4


def test_wrong_textbook_restocks_none(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Accounting", 10)
    assert database.find_textbook(db_file, "Business Statistics")["stock"] == 0
    assert database.find_textbook(db_file, "Intro to Accounting")["stock"] == 4


def test_wrong_textbook_not_found(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_textbook(db_file, "NotATextbook") is None
