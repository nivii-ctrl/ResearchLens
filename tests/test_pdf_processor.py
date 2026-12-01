from pdf_processor import chunk_text

def test_chunk_text_empty():
    assert chunk_text("") == []

def test_chunk_text_short():
    chunks = chunk_text("one two three four", words_per_chunk=10, overlap=2)
    assert chunks == ["one two three four"]

def test_chunk_text_overlap():
    words = " ".join(str(i) for i in range(20))
    chunks = chunk_text(words, words_per_chunk=8, overlap=2)
    assert len(chunks) >= 2
    assert chunks[0].split()[-2:] == chunks[1].split()[:2]
