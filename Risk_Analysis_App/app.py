from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from typing import Optional
import os
import sys

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "risk_analysis.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

db = SQLAlchemy(app)

# Helper function to safely convert form values to integers
def safe_int(value, default=None):
    """Safely convert a value to integer, returning None for empty strings"""
    if value is None or value == '' or value == '0':
        return default
    try:
        result = int(value)
        return result if result > 0 else default
    except (ValueError, TypeError):
        return default

# Database Models
class Threat(db.Model):
    __tablename__ = 'threats'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    impact_score = db.Column(db.Integer, nullable=False)  # 1-5
    likelihood_score = db.Column(db.Integer, nullable=False)  # 1-5
    total_risk = db.Column(db.Integer)  # impact × likelihood
    risk_level = db.Column(db.String(20))  # Low, Medium, High, Critical
    countermeasure = db.Column(db.Text)
    residual_impact = db.Column(db.Integer)  # After mitigation
    residual_likelihood = db.Column(db.Integer)  # After mitigation
    residual_risk = db.Column(db.Integer)
    residual_level = db.Column(db.String(20))
    mitigation_status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, 
                 name: str,
                 impact_score: int,
                 likelihood_score: int,
                 description: Optional[str] = None,
                 countermeasure: Optional[str] = None,
                 residual_impact: Optional[int] = None,
                 residual_likelihood: Optional[int] = None,
                 mitigation_status: str = 'pending',
                 **kwargs):
        super().__init__(**kwargs)
        self.name = name
        self.description = description
        self.impact_score = impact_score
        self.likelihood_score = likelihood_score
        self.countermeasure = countermeasure
        self.residual_impact = residual_impact
        self.residual_likelihood = residual_likelihood
        self.mitigation_status = mitigation_status
    
    def calculate_risk(self):
        """Calculate total risk and determine risk level"""
        self.total_risk = self.impact_score * self.likelihood_score
        
        if self.total_risk <= 5:
            self.risk_level = 'Low'
        elif self.total_risk <= 12:
            self.risk_level = 'Medium'
        elif self.total_risk <= 19:
            self.risk_level = 'High'
        else:
            self.risk_level = 'Critical'
    
    def calculate_residual_risk(self):
        """Calculate residual risk after applying countermeasures"""
        if self.residual_impact and self.residual_likelihood:
            self.residual_risk = self.residual_impact * self.residual_likelihood
            
            if self.residual_risk <= 5:
                self.residual_level = 'Low'
            elif self.residual_risk <= 12:
                self.residual_level = 'Medium'
            elif self.residual_risk <= 19:
                self.residual_level = 'High'
            else:
                self.residual_level = 'Critical'
        else:
            self.residual_risk = self.total_risk
            self.residual_level = self.risk_level
    
    def has_mitigation(self):
        """Check if countermeasures have been defined"""
        return bool(self.countermeasure and self.countermeasure.strip())
    
    def has_residual_assessment(self):
        """Check if residual risk has been assessed"""
        return self.residual_impact is not None and self.residual_likelihood is not None

# Routes
@app.route('/')
def index():
    """Main dashboard showing all threats and risk summary"""
    threats = Threat.query.order_by(Threat.total_risk.desc()).all() # type: ignore
    
    # Calculate summary statistics
    total_threats = len(threats)
    
    pending_mitigation = sum(1 for t in threats if not t.has_mitigation())
    mitigated_threats = sum(1 for t in threats if t.has_mitigation())
    
    # Count risks by level
    risk_counts = {
        'Critical': 0,
        'High': 0,
        'Medium': 0,
        'Low': 0
    }
    
    residual_counts = {
        'Critical': 0,
        'High': 0,
        'Medium': 0,
        'Low': 0
    }
    
    total_risk_sum = 0
    residual_risk_sum = 0
    
    for threat in threats:
        if threat.risk_level in risk_counts:
            risk_counts[threat.risk_level] += 1
        if threat.residual_level in residual_counts:
            residual_counts[threat.residual_level] += 1
        
        total_risk_sum += threat.total_risk
        residual_risk_sum += threat.residual_risk if threat.residual_risk else threat.total_risk
    
    improvement = total_risk_sum - residual_risk_sum
    improvement_percentage = (improvement / total_risk_sum * 100) if total_risk_sum > 0 else 0
    
    return render_template('index.html', 
                         threats=threats,
                         total_threats=total_threats,
                         pending_mitigation=pending_mitigation,
                         mitigated_threats=mitigated_threats,
                         risk_counts=risk_counts,
                         residual_counts=residual_counts,
                         total_risk_sum=total_risk_sum,
                         residual_risk_sum=residual_risk_sum,
                         improvement=improvement,
                         improvement_percentage=improvement_percentage)

@app.route('/threat/new', methods=['GET', 'POST'])
def new_threat():
    """Create a new threat entry"""
    if request.method == 'POST':
        countermeasure = request.form.get('countermeasure', '').strip()
        
        threat = Threat(
            name=request.form['name'],
            description=request.form.get('description', ''),
            impact_score=safe_int(request.form['impact_score'], 1),
            likelihood_score=safe_int(request.form['likelihood_score'], 1),
            countermeasure=countermeasure if countermeasure else None,
            residual_impact=safe_int(request.form.get('residual_impact', 0)),
            residual_likelihood=safe_int(request.form.get('residual_likelihood', 0)),
            mitigation_status='pending' if not countermeasure else 'in_progress'
        )
        
        threat.calculate_risk()
        threat.calculate_residual_risk()
        
        db.session.add(threat)
        db.session.commit()
        
        return redirect(url_for('index'))
    
    return render_template('threat_form.html', threat=None)

@app.route('/threat/<int:id>/edit', methods=['GET', 'POST'])
def edit_threat(id):
    """Edit an existing threat"""
    threat = Threat.query.get_or_404(id)
    
    if request.method == 'POST':
        threat.name = request.form['name']
        threat.description = request.form.get('description', '')
        threat.impact_score = safe_int(request.form['impact_score'], threat.impact_score)
        threat.likelihood_score = safe_int(request.form['likelihood_score'], threat.likelihood_score)
        
        countermeasure = request.form.get('countermeasure', '').strip()
        threat.countermeasure = countermeasure if countermeasure else None
        
        threat.residual_impact = safe_int(request.form.get('residual_impact', 0))
        threat.residual_likelihood = safe_int(request.form.get('residual_likelihood', 0))
        
        if countermeasure and threat.residual_impact and threat.residual_likelihood:
            threat.mitigation_status = 'completed'
        elif countermeasure:
            threat.mitigation_status = 'in_progress'
        else:
            threat.mitigation_status = 'pending'
        
        threat.calculate_risk()
        threat.calculate_residual_risk()
        threat.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return redirect(url_for('index'))
    
    return render_template('threat_form.html', threat=threat)

@app.route('/threat/<int:id>/delete', methods=['POST'])
def delete_threat(id):
    """Delete a threat"""
    threat = Threat.query.get_or_404(id)
    db.session.delete(threat)
    db.session.commit()
    
    return redirect(url_for('index'))

@app.route('/api/dashboard-data')
def dashboard_data():
    """API endpoint for dashboard charts"""
    threats = Threat.query.all()
    
    risk_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
    residual_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
    
    for threat in threats:
        if threat.risk_level in risk_counts:
            risk_counts[threat.risk_level] += 1
        if threat.residual_level in residual_counts:
            residual_counts[threat.residual_level] += 1
    
    return jsonify({
        'risk_counts': risk_counts,
        'residual_counts': residual_counts
    })

@app.route('/load-sample-data')
def load_sample_data():
    """Load sample data from Dis-Chem case study"""
    # Clear existing data
    Threat.query.delete()
    
    # Sample threats from the Dis-Chem breach
    sample_threats = [
        {
            'name': 'Brute-force attacks on weak passwords',
            'description': 'Third-party vendor Grapevine Interactive had weak password policies that allowed attackers to gain unauthorised access through repeated login attempts.',
            'impact_score': 5,
            'likelihood_score': 4,
            'countermeasure': 'Enforce strong password policies with minimum complexity requirements, implement account lockout after failed attempts, and deploy multi-factor authentication (MFA) on all systems.',
            'residual_impact': 5,
            'residual_likelihood': 2
        },
        {
            'name': 'Lack of multi-factor authentication',
            'description': 'Customer-facing systems and vendor portals did not require MFA, making it easier for attackers to compromise accounts once passwords were obtained.',
            'impact_score': 5,
            'likelihood_score': 4,
            'countermeasure': 'Deploy MFA across all customer-facing platforms and third-party vendor access points. Use authenticator apps or hardware tokens for high-risk accounts.',
            'residual_impact': 4,
            'residual_likelihood': 2
        },
        {
            'name': 'Poor monitoring and detection controls',
            'description': 'The breach went undetected for some time because there were no proper monitoring systems to flag unusual login patterns or brute-force attempts.',
            'impact_score': 4,
            'likelihood_score': 4,
            'countermeasure': 'Implement Security Information and Event Management (SIEM) tools to monitor login attempts, failed authentications, and suspicious activity in real time.',
            'residual_impact': 3,
            'residual_likelihood': 2
        },
        {
            'name': 'Insider threat at third-party vendor',
            'description': 'There is always a risk that employees or contractors at the vendor may misuse access to customer data, either intentionally or through negligence.',
            'impact_score': 4,
            'likelihood_score': 3,
            'countermeasure': 'Conduct background checks on vendor staff, enforce least-privilege access controls, and require regular security awareness training for all personnel handling customer data.',
            'residual_impact': 3,
            'residual_likelihood': 2
        },
        {
            'name': 'Non-compliance with POPIA notification requirements',
            'description': 'Dis-Chem failed to directly notify affected customers about the breach in a timely manner, which is a requirement under the Protection of Personal Information Act (POPIA).',
            'impact_score': 4,
            'likelihood_score': 5,
            'countermeasure': 'Establish a formal incident response plan that includes direct customer notification procedures, legal review processes, and coordination with the Information Regulator.',
            'residual_impact': 2,
            'residual_likelihood': 2
        },
        {
            'name': 'Inadequate vendor security oversight',
            'description': 'Dis-Chem did not have sufficient contractual security requirements or regular audits in place to ensure that Grapevine Interactive maintained proper security standards.',
            'impact_score': 5,
            'likelihood_score': 4,
            'countermeasure': 'Establish formal third-party risk management policies, conduct regular security audits of vendors, and include POPIA compliance clauses in all contracts.',
            'residual_impact': 4,
            'residual_likelihood': 3
        }
    ]
    
    for threat_data in sample_threats:
        threat = Threat(**threat_data)
        threat.calculate_risk()
        threat.calculate_residual_risk()
        db.session.add(threat)
    
    db.session.commit()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    try:
        with app.app_context():
            db.create_all()
            print("\n" + "=" * 60)
            print("Database initialized successfully!")
            print("Access the app at: http://0.0.0.0:5000")
            print("=" * 60 + "\n")
    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR: Could not initialize database")
        print(f"Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Check if the database file is accessible")
        print("2. Ensure you have write permissions in this directory")
        print("3. Try deleting risk_analysis.db and running again")
        print("=" * 60 + "\n")
        sys.exit(1)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
