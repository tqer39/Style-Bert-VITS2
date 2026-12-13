import importlib
import shutil
import sys

import nltk
import pytest


def test_g2p_oov_word_with_legacy_tagger_only(tmp_path, monkeypatch):
    # 旧 averaged_perceptron_tagger だけがある環境でも、辞書外の語の g2p が通ること
    monkeypatch.setattr(nltk.data, "path", [str(tmp_path)])
    for name in ("averaged_perceptron_tagger", "cmudict"):
        assert nltk.download(name, download_dir=str(tmp_path), quiet=True)
    # 今の nltk で旧データを取ると新データも一緒に入るため、旧 nltk で取った状態に戻す
    shutil.rmtree(tmp_path / "taggers/averaged_perceptron_tagger_eng")
    (tmp_path / "taggers/averaged_perceptron_tagger_eng.zip").unlink()
    with pytest.raises(LookupError):
        nltk.data.find("taggers/averaged_perceptron_tagger_eng/")

    # G2p はモジュール読み込み時に初期化されるため、読み込み直す
    for mod in ("style_bert_vits2.nlp.english.g2p", "g2p_en", "g2p_en.g2p"):
        monkeypatch.delitem(sys.modules, mod, raising=False)
    english_g2p = importlib.import_module("style_bert_vits2.nlp.english.g2p")

    word = "zorbleflix"
    assert word.upper() not in english_g2p.eng_dict
    phones, tones, _ = english_g2p.g2p(word)
    assert len(phones) > 2
    assert len(phones) == len(tones)
