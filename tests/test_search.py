from vault.search import highlight, query_parser, tokenize


def test_the_tokenizer_strips_punctuation_and_possessives():
    assert tokenize.words("Bahrain's budget, in Sitra.") == ["bahrain", "budget", "sitra"]


def test_the_query_parser_reads_words_and_exclusions():
    query = query_parser.parse("budget -sport")
    assert query.terms == ["budget"]
    assert query.excluded == ["sport"]


def test_the_search_page_finds_a_word(client):
    response = client.get("/search?q=budget")
    assert response.status_code == 200
    assert "results for budget" in response.text
    assert "<mark>budget</mark>" in response.text.lower()


def test_an_empty_search_shows_the_form(client):
    response = client.get("/search")
    assert response.status_code == 200
    assert "results for" not in response.text


def test_highlight_marks_a_word():
    assert highlight.mark("the budget", ["budget"]) == "the <mark>budget</mark>"
