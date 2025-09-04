 - project_dashboard
PRIMARY - unit_id
FOREIGN - unit_id REFERENCES unit_rtl(id)

 - unit_rtl
PRIMARY - id

 - unit_tests
PRIMARY - id
FOREIGN - unit_id REFERENCES unit_rtl(id)

 - unit_test_names
PRIMARY - id
FOREIGN - unit_tests_ref REFERENCES unit_tests(id)

 - test_runs
PRIMARY - id
FOREIGN - git_commit REFERENCES project_dashboard(git_commit)
FOREIGN - unit_rtl_id REFERENCES unit_rtl(id)

 - signoff_runs
PRIMARY - id
FOREIGN - git_commit REFERENCES project_dashboard(git_commit)
FOREIGN - unit_rtl_id REFERENCES unit_rtl(id)

 - bugs
PRIMARY - id
FOREIGN - test_run_id REFERENCES test_runs(id)