.PHONY: check

check:
	python3 scripts/check_comments.py
	python3 -m unittest discover -s tests -v
