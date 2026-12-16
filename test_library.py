import pytest
from library import Book, Member, Library


# テスト専用のデータベースを準備する
@pytest.fixture
def library(tmp_path):
    db_path = tmp_path / "test_library.db"
    return Library(db_path)


# ① 書籍を正常に登録できるか確認する
def test_add_book(library):

    book = Book("Python入門", 1)

    result = library.add_book(book)

    assert result is True

    books = library.get_books()

    assert len(books) == 1
    assert books[0].book_id == 1
    assert books[0].title == "Python入門"
    assert books[0].is_borrowed is False


# ② 同じ書籍IDを重複登録できないことを確認する
def test_duplicate_book(library):

    book1 = Book("Python入門", 1)
    book2 = Book("SQL入門", 1)

    assert library.add_book(book1) is True
    assert library.add_book(book2) is False

    books = library.get_books()

    assert len(books) == 1
    assert books[0].title == "Python入門"


# ③ 会員を正常に登録できるか確認する
def test_add_member(library):

    member = Member(1, "田中")

    assert library.add_member(member) is True

    registered_member = library.get_member(1)

    assert registered_member is not None
    assert registered_member.member_id == 1
    assert registered_member.name == "田中"


# ④ 同じ会員IDを重複登録できないことを確認する
def test_duplicate_member(library):

    member1 = Member(1, "田中")
    member2 = Member(1, "佐藤")

    assert library.add_member(member1) is True
    assert library.add_member(member2) is False

    registered_member = library.get_member(1)

    assert registered_member.name == "田中"


# ⑤ 会員が書籍を借りられるか確認する
def test_borrow_book(library):

    book = Book("Python入門", 1)
    member = Member(1, "田中")

    assert library.add_book(book) is True
    assert library.add_member(member) is True

    assert library.borrow_book(1, 1) is True

    books = library.get_books()

    assert books[0].is_borrowed is True

    borrowed_books = library.get_borrowed_books(1)

    assert len(borrowed_books) == 1
    assert borrowed_books[0].book_id == 1


# ⑥ 貸出中の書籍を再度借りられないことを確認する
def test_double_borrow(library):

    book = Book("Python入門", 1)

    member1 = Member(1, "田中")
    member2 = Member(2, "佐藤")

    assert library.add_book(book) is True
    assert library.add_member(member1) is True
    assert library.add_member(member2) is True

    assert library.borrow_book(1, 1) is True

    # 同じ会員による二重貸出を防止する
    assert library.borrow_book(1, 1) is False

    # 別の会員による二重貸出を防止する
    assert library.borrow_book(1, 2) is False

    history = library.get_borrowing_history()

    assert len(history) == 1


# ⑦ 借りた会員が書籍を返却できるか確認する
def test_return_book(library):

    book = Book("Python入門", 1)
    member = Member(1, "田中")

    assert library.add_book(book) is True
    assert library.add_member(member) is True

    assert library.borrow_book(1, 1) is True
    assert library.return_book(1, 1) is True

    books = library.get_books()

    assert books[0].is_borrowed is False

    borrowed_books = library.get_borrowed_books(1)

    assert len(borrowed_books) == 0


# ⑧ 別の会員は書籍を返却できないことを確認する
def test_wrong_member_return(library):

    book = Book("Python入門", 1)

    member1 = Member(1, "田中")
    member2 = Member(2, "佐藤")

    assert library.add_book(book) is True
    assert library.add_member(member1) is True
    assert library.add_member(member2) is True

    assert library.borrow_book(1, 1) is True

    # 借りていない会員による返却を拒否する
    assert library.return_book(1, 2) is False

    books = library.get_books()

    # 貸出状態が変わっていないことを確認する
    assert books[0].is_borrowed is True

    history = library.get_borrowing_history()

    assert len(history) == 1
    assert history[0]["return_date"] is None

    # 正しい会員は返却できる
    assert library.return_book(1, 1) is True


# ⑨ 貸出・返却履歴が正しく保存されるか確認する
def test_borrowing_history(library):

    book = Book("Python入門", 1)
    member = Member(1, "田中")

    assert library.add_book(book) is True
    assert library.add_member(member) is True

    # 書籍を借りる
    assert library.borrow_book(1, 1) is True

    history = library.get_borrowing_history()

    assert len(history) == 1

    assert history[0]["book_id"] == 1
    assert history[0]["book_title"] == "Python入門"
    assert history[0]["member_id"] == 1
    assert history[0]["member_name"] == "田中"
    assert history[0]["borrow_date"] is not None
    assert history[0]["return_date"] is None

    # 書籍を返却する
    assert library.return_book(1, 1) is True

    history = library.get_borrowing_history()

    assert len(history) == 1
    assert history[0]["return_date"] is not None

    # 同じ書籍をもう一度借りる
    assert library.borrow_book(1, 1) is True

    history = library.get_borrowing_history()

    # 過去の貸出履歴も残っていることを確認する
    assert len(history) == 2

    returned_records = [
        record for record in history
        if record["return_date"] is not None
    ]

    active_records = [
        record for record in history
        if record["return_date"] is None
    ]

    assert len(returned_records) == 1
    assert len(active_records) == 1