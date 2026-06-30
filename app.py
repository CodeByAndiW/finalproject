from flask import Flask, jsonify, request, abort
import json
import os
from datetime import datetime

app = Flask(__name__)
COURSES_FILE = 'courses.json'

def load_courses():
    """Load courses from the JSON file."""
    if not os.path.exists(COURSES_FILE):
        # Create an empty courses.json file if it doesn't exist
        with open(COURSES_FILE, 'w') as file:
            json.dump([], file)
    
    try:
        with open(COURSES_FILE, 'r') as file:
            courses = json.load(file)
        return courses
    except json.JSONDecodeError:
        # Handle invalid JSON format in the file
        abort(500, description="Invalid JSON format in courses.json")
        
def save_courses(courses):
    """Save courses to the JSON file."""
    try:
        with open(COURSES_FILE, 'w') as file:
            json.dump(courses, file, indent=4)
    except IOError:
        # Handle file write errors
        abort(500, description="Error writing to courses.json")



def validate_course_data(data):
    """Validate the course data."""
    required_fields = ['name', 'description', 'target_date', 'status']
    for field in required_fields:
        if field not in data:
            abort(400, description=f"Missing required field: {field}")
    
    if data['status'] not in ['Not Started', 'In Progress', 'Completed']:
        abort(400, description="Invalid status. Must be 'Not Started', 'In Progress', or 'Completed'")

    try:
        datetime.strptime(data['target_date'], '%Y-%m-%d')
    except ValueError:
        abort(400, description="Invalid target_date format. Must be YYYY-MM-DD")

@app.route('/api/courses', methods=['POST'])
def add_course():
    """Add a new course."""
    data = request.get_json()
    validate_course_data(data)
    
    courses = load_courses()
    new_id = len(courses) + 1
    data['id'] = new_id
    data['created_at'] = datetime.now().isoformat()
    courses.append(data)
    save_courses(courses) 
    return jsonify(data), 201

@app.route('/api/courses', methods=['GET'])
def get_all_courses():
    """Get all courses."""
    courses = load_courses()
    return jsonify(courses)

@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """Get a specific course."""
    courses = load_courses()
    course = next((course for course in courses if course['id'] == course_id), None)
    if course:
        return jsonify(course)
    else:
        abort(404, description="Course not found")

@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    data = request.get_json()
    courses = load_courses()
    
    course_index = next((i for i, c in enumerate(courses) if c['id'] == course_id), None)
    
    if course_index is None:
        return jsonify({'success': False, 'error': 'Course not found'}), 404
    
    # Update fields if provided
    course = courses[course_index]
    if 'name' in data:
        course['name'] = data['name']
    if 'description' in data:
        course['description'] = data['description']
    if 'target_date' in data:
        course['target_date'] = data['target_date']
    if 'status' in data:
        course['status'] = data['status']
    
    save_courses(courses)
    
    return jsonify({
        'success': True,
        'message': 'Course updated successfully',
        'course': course
    }), 200

@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    """Delete a course."""
    courses = load_courses()
    course = next((course for course in courses if course['id'] == course_id), None)
    if course:
        courses.remove(course)
        save_courses(courses)
        return '', 204
    else:
        abort(404, description="Course not found")
@app.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return jsonify({'error': 'Bad request', 'message': str(error.description)}), 400

@app.errorhandler(404)
def not_found(error):
    """Handle not found errors."""
    return jsonify({'error': 'Not found', 'message': str(error.description)}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    return jsonify({'error': 'Internal server error', 'message': str(error.description)}), 500

if __name__ == '__main__':
    app.run(debug=True)
