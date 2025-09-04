# Import libraries
from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

# Function and sql query to get unit status
def get_unit_status():
	con = sqlite3.connect('data.db') # Establish database connection
	con.row_factory = sqlite3.Row
	cur = con.cursor() # Create a cursor object

	query = '''
	SELECT pd.unit_id, pd.unit_name,
		   (
			   SELECT tr.status
			   FROM test_runs tr
			   WHERE tr.unit_rtl_id = pd.unit_id
			   ORDER BY tr.id DESC LIMIT 1
		   ) AS test_status,
		   (
			   SELECT sr.status
			   FROM signoff_runs sr
			   WHERE sr.unit_rtl_id = pd.unit_id
			   ORDER BY sr.id DESC LIMIT 1
		   ) AS signoff_status
	FROM project_dashboard pd
	ORDER BY pd.unit_id ASC
	'''

	cur.execute(query) # Execute the query
	units = cur.fetchall() # Fetch all results
	con.close() # Close the database connection
	return units # Return the list of units

# Dashboard route
@app.route('/')
def index():
	units = get_unit_status()
	table_data = []
	for row in units:
		table_data.append({
			'unit_id': row['unit_id'],
			'unit_name': row['unit_name'],
			'test_status': 'Pass' if row['test_status'] == 1 else 'Fail',
			'signoff_status': 'Pass' if row['signoff_status'] == 1 else 'Fail' if row['signoff_status'] == 0 else 'N/A'
		})
	return render_template('index.html', units=table_data) # Render dashboard page

# Unit details page
@app.route('/unit/<int:unit_id>')
def unit_details(unit_id):
	con = sqlite3.connect('data.db')
	con.row_factory = sqlite3.Row
	cur = con.cursor()

	# Get unit name
	cur.execute('SELECT unit_name FROM project_dashboard WHERE unit_id=?', (unit_id,))
	unit_row = cur.fetchone()
	unit_name = unit_row['unit_name'] if unit_row else 'Unknown'

	# Get open bugs
	open_bugs_query = '''
		SELECT b.details, b.status, tr.git_commit, tr.id as test_run_id
		FROM bugs b
		JOIN test_runs tr ON b.test_run_id = tr.id
		WHERE tr.unit_rtl_id = ? AND b.status IN ('opened','assigned')
		ORDER BY tr.id DESC
	'''
	cur.execute(open_bugs_query, (unit_id,))
	open_bugs = cur.fetchall()

	# Get failing tests
	fail_tests_query = '''
		SELECT tr.git_commit, tr.log_url, tr.start_time, tr.stop_time
		FROM test_runs tr
		WHERE tr.unit_rtl_id = ? AND tr.status = 0
		ORDER BY tr.id DESC
		LIMIT 5
	'''
	cur.execute(fail_tests_query, (unit_id,))
	failing_tests = cur.fetchall()

	# Get signoff history
	signoff_query = '''
		SELECT git_commit, log_url, start_time, stop_time, status
		FROM signoff_runs
		WHERE unit_rtl_id = ?
		ORDER BY id DESC
	'''
	cur.execute(signoff_query, (unit_id,))
	signoff_history = cur.fetchall()

	con.close()
	return render_template('unit_details.html', unit_name=unit_name, open_bugs=open_bugs, failing_tests=failing_tests, signoff_history=signoff_history) # Render unit details page

# Run the app
if __name__ == '__main__':
	app.run(debug=True)
#	app.run(host='0.0.0.0', port=443, debug=True)