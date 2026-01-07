"""
Database initialization script
Run this to create all tables and load sample data
"""
import sys
import os

# Add parent directory to path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db, Threat

def load_sample_data():
    """Load sample data from Dis-Chem case study"""
    # Check if data already exists
    if Threat.query.first():
        print("\nSample data already exists. Skipping...")
        return
    
    print("\nLoading sample data from Dis-Chem case study...")
    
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
    print(f"Successfully loaded {len(sample_threats)} sample threats!")

def init_database():
    """Initialize SQLite database"""
    print("\n" + "=" * 60)
    print("Risk Analysis Database Initialization")
    print("=" * 60)
    
    with app.app_context():
        print(f"\nCreating SQLite database...")
        print(f"Location: {os.path.join(os.path.dirname(__file__), '..', 'risk_analysis.db')}")
        
        db.create_all()
        print("\n✓ Database tables created successfully!")
        
        # Load sample data
        load_sample_data()
        
        print("\n" + "=" * 60)
        print("Database initialization complete!")
        print("\nYou can now run the application with:")
        print("  python app.py")
        print("\nOr access it at: http://127.0.0.1:5000")
        print("=" * 60 + "\n")

if __name__ == '__main__':
    init_database()
