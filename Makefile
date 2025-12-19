CACHE_DIR=var/cache/
SPECIFICATION_DIR=var/specification/

FILES=\
	$(CACHE_DIR)community-members.html\
	$(CACHE_DIR)organisation.csv\
	$(SPECIFICATION_DIR)award.csv\
	$(SPECIFICATION_DIR)project-organisation.csv

report.md: community-members.txt report.py $(FILES)
	python3 bin/report.py > $@

$(CACHE_DIR)community-members.html:
	@mkdir -p var/cache/
	curl -Lqs 'https://opendigitalplanning.org/community-members' > $@

$(CACHE_DIR)organisation.csv:
	@mkdir -p $(CACHE_DIR)
	curl -qfsL "https://files.planning.data.gov.uk/organisation-collection/dataset/organisation.csv" > $@

$(SPECIFICATION_DIR)%:
	@mkdir -p $(SPECIFICATION_DIR)
	curl -qfsL 'https://raw.githubusercontent.com/digital-land/specification/main/specification/$(notdir $@)' > $@

clobber::
	rm -f report.md

clean::
	rm -rf var/
