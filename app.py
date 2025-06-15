#!/usr/bin/env python3
"""
Resume Analyzer Web Application
Modern Flask web app with beautiful UI for resume analysis
"""

import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename
from resume_analyzer import ResumeAnalyzer
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your-secret-key-here')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
RESULTS_FOLDER = 'results'

# Ensure directories exist
Path(UPLOAD_FOLDER).mkdir(exist_ok=True)
Path(RESULTS_FOLDER).mkdir(exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_analysis_result(candidate_name, analysis_data, invitation=None):
    """Save analysis results to JSON file for future reference"""
    try:
        result = {
            'candidate_name': candidate_name,
            'timestamp': datetime.now().isoformat(),
            'analysis': json.loads(analysis_data) if isinstance(analysis_data, str) else analysis_data,
            'invitation': invitation
        }
        
        filename = f"{candidate_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = Path(RESULTS_FOLDER) / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Analysis saved to {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Error saving analysis: {e}")
        return None

@app.route('/')
def index():
    """Main page with upload interface"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file selected'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload a PDF file.'}), 400
        
        # Secure filename and save
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(filepath)
        
        # Initialize analyzer
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            return jsonify({'error': 'OpenAI API key not configured'}), 500
        
        analyzer = ResumeAnalyzer(api_key)
        
        # Extract candidate name from filename
        candidate_name = Path(filename).stem.replace("Resume", "").replace("CV", "").strip()
        if not candidate_name:
            candidate_name = f"Candidate_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Analyze resume
        logger.info(f"Analyzing resume for {candidate_name}")
        
        # Extract text
        resume_text = analyzer.extract_text_from_pdf(filepath)
        if not resume_text:
            os.remove(filepath)  # Clean up
            return jsonify({'error': 'Failed to extract text from PDF'}), 400
        
        # Get analysis
        analysis = analyzer.analyze_resume_with_openai(resume_text, candidate_name)
        if not analysis:
            os.remove(filepath)  # Clean up
            return jsonify({'error': 'Failed to analyze resume'}), 500
        
        # Generate interview invitation if qualified
        invitation = analyzer.generate_interview_invitation(candidate_name, analysis, resume_text)
        
        # Parse analysis for response
        try:
            analysis_data = json.loads(analysis)
            overall = analysis_data['overall_assessment']
            
            # Determine if candidate is selected
            match_percentage = overall.get('match_percentage', '0%')
            total_score = overall.get('total_score', 0)
            
            if isinstance(match_percentage, str):
                match_percentage_num = int(match_percentage.replace('%', ''))
            else:
                match_percentage_num = match_percentage
            
            # Check critical skills
            skill_verification = overall.get('skill_verification', {})
            critical_skills_met = (
                skill_verification.get('nextjs_found', False) and
                skill_verification.get('axios_found', False) and
                skill_verification.get('json_found', False) and
                skill_verification.get('react_found', False)
            )
            
            # Updated selection criteria
            is_selected = (
                critical_skills_met and
                match_percentage_num >= 85 and 
                total_score >= 85 and 
                overall['eligibility'] in ['EXCELLENT_MATCH', 'GOOD_MATCH'] and
                overall['recommendation'] in ['STRONG_HIRE', 'INTERVIEW']
            )
        
            # Save results
            save_analysis_result(candidate_name, analysis_data, invitation)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            response_data = {
                    'success': True,
                    'candidate_name': candidate_name,
                    'analysis': analysis_data,
                    'invitation': invitation,
                    'is_selected': is_selected,
                    'critical_skills_met': critical_skills_met,
                    'summary': {
                        'score': total_score,
                        'match_percentage': match_percentage,
                        'eligibility': overall['eligibility'],
                        'recommendation': overall['recommendation'],
                        'key_strengths': overall.get('key_strengths', []),
                        'missing_skills': overall.get('missing_mandatory', []),
                        'critical_missing': overall.get('critical_missing', []),
                        'skill_verification': skill_verification
                    }
                }
            
            return jsonify(response_data)
        
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing analysis: {e}")
            os.remove(filepath)  # Clean up
            return jsonify({'error': 'Invalid analysis response format'}), 500
        
    except Exception as e:
        logger.error(f"Error in upload_file: {e}")
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/results')
def view_results():
    """View all previous analysis results"""
    try:
        results = []
        results_path = Path(RESULTS_FOLDER)
        
        for json_file in results_path.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results.append({
                        'filename': json_file.name,
                        'candidate_name': data.get('candidate_name', 'Unknown'),
                        'timestamp': data.get('timestamp', ''),
                        'score': data.get('analysis', {}).get('overall_assessment', {}).get('total_score', 0),
                        'eligibility': data.get('analysis', {}).get('overall_assessment', {}).get('eligibility', 'Unknown')
                    })
            except Exception as e:
                logger.error(f"Error reading {json_file}: {e}")
                continue
        
        # Sort by timestamp (newest first)
        results.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return render_template('results.html', results=results)
        
    except Exception as e:
        logger.error(f"Error in view_results: {e}")
        flash('Error loading results', 'error')
        return redirect(url_for('index'))

@app.route('/result/<filename>')
def view_result_detail(filename):
    """View detailed analysis result"""
    try:
        filepath = Path(RESULTS_FOLDER) / filename
        if not filepath.exists():
            flash('Result not found', 'error')
            return redirect(url_for('view_results'))
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return render_template('result_detail.html', result=data)
        
    except Exception as e:
        logger.error(f"Error in view_result_detail: {e}")
        flash('Error loading result details', 'error')
        return redirect(url_for('view_results'))

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'openai_configured': bool(os.getenv('OPENAI_API_KEY'))
    })

@app.errorhandler(413)
def file_too_large(e):
    """Handle file too large errors"""
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

@app.route('/health')
def detailed_health_check():
    """Detailed health check endpoint for monitoring and Docker"""
    try:
        # Basic health checks
        import psutil
        import time
        
        # Check system resources
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Check if OpenAI API key is configured
        api_key_configured = bool(os.getenv('OPENAI_API_KEY'))
        
        # Check if required directories exist
        upload_dir_exists = os.path.exists(UPLOAD_FOLDER)
        results_dir_exists = os.path.exists(RESULTS_FOLDER)
        
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0',
            'system': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available': memory.available,
                'disk_percent': disk.percent,
                'disk_free': disk.free
            },
            'application': {
                'api_key_configured': api_key_configured,
                'upload_dir_exists': upload_dir_exists,
                'results_dir_exists': results_dir_exists,
                'max_content_length': app.config.get('MAX_CONTENT_LENGTH', 'Not set')
            }
        }
        
        # Determine overall health
        if (cpu_percent > 90 or 
            memory.percent > 90 or 
            disk.percent > 95 or 
            not api_key_configured or 
            not upload_dir_exists or 
            not results_dir_exists):
            health_status['status'] = 'unhealthy'
            return jsonify(health_status), 503
        
        return jsonify(health_status), 200
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 503

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal error: {e}")
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Check for required environment variables
    if not os.getenv('OPENAI_API_KEY'):
        print("⚠️  Warning: OPENAI_API_KEY not found in environment variables")
        print("Please set your OpenAI API key in the .env file")
    
    # Run the application
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('FLASK_PORT', 5000))
    
    print(f"🚀 Starting Resume Analyzer Web Application")
    print(f"📝 Upload your resumes at: http://localhost:{port}")
    print(f"📊 View results at: http://localhost:{port}/results")
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
