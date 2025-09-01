from flask import Flask, render_template, request, jsonify, send_file
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange
import json
import csv
import io
from datetime import datetime, timedelta
import os
import google.generativeai as genai
from config import GEMINI_API_KEY, SECRET_KEY, DEBUG, HOST, PORT
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Gemini model
try:
    model = genai.GenerativeModel('gemini-1.5-flash')
    print("✓ Gemini API initialized successfully")
except Exception as e:
    print(f"⚠️ Warning: Could not initialize Gemini model: {e}")
    print("   Custom goals will use fallback recommendations")
    model = None

# Predefined skill graph with prerequisites and difficulty levels
SKILL_GRAPH = {
    "Python Programming": {
        "difficulty": "beginner",
        "prerequisites": [],
        "estimated_hours": 40,
        "resources": [
            {"name": "Python.org Tutorial", "url": "https://docs.python.org/3/tutorial/", "type": "Official Documentation"},
            {"name": "Codecademy Python Course", "url": "https://www.codecademy.com/learn/learn-python-3", "type": "Interactive Course"}
        ]
    },
    "Data Structures": {
        "difficulty": "beginner",
        "prerequisites": ["Python Programming"],
        "estimated_hours": 30,
        "resources": [
            {"name": "GeeksforGeeks Data Structures", "url": "https://www.geeksforgeeks.org/data-structures/", "type": "Tutorial"},
            {"name": "Python Data Structures Video", "url": "https://www.youtube.com/watch?v=pkYVOmU3MgA", "type": "Video Tutorial"}
        ]
    },
    "Algorithms": {
        "difficulty": "intermediate",
        "prerequisites": ["Data Structures"],
        "estimated_hours": 50,
        "resources": [
            {"name": "Introduction to Algorithms (CLRS)", "url": "https://mitpress.mit.edu/books/introduction-algorithms-third-edition", "type": "Book"},
            {"name": "LeetCode Problems", "url": "https://leetcode.com/", "type": "Practice Platform"}
        ]
    },
    "Machine Learning Basics": {
        "difficulty": "intermediate",
        "prerequisites": ["Python Programming", "Algorithms"],
        "estimated_hours": 60,
        "resources": [
            {"name": "Coursera ML Course", "url": "https://www.coursera.org/learn/machine-learning", "type": "Online Course"},
            {"name": "Scikit-learn Tutorial", "url": "https://scikit-learn.org/stable/tutorial/", "type": "Documentation"}
        ]
    },
    "Deep Learning": {
        "difficulty": "advanced",
        "prerequisites": ["Machine Learning Basics"],
        "estimated_hours": 80,
        "resources": [
            {"name": "Deep Learning Book", "url": "https://www.deeplearningbook.org/", "type": "Book"},
            {"name": "Fast.ai Course", "url": "https://course.fast.ai/", "type": "Online Course"}
        ]
    },
    "Web Development": {
        "difficulty": "beginner",
        "prerequisites": ["Python Programming"],
        "estimated_hours": 45,
        "resources": [
            {"name": "Flask Documentation", "url": "https://flask.palletsprojects.com/", "type": "Documentation"},
            {"name": "Django Tutorial", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "type": "Tutorial"}
        ]
    },
    "Database Design": {
        "difficulty": "intermediate",
        "prerequisites": ["Web Development"],
        "estimated_hours": 35,
        "resources": [
            {"name": "SQL Tutorial", "url": "https://www.w3schools.com/sql/", "type": "Tutorial"},
            {"name": "PostgreSQL Documentation", "url": "https://www.postgresql.org/docs/", "type": "Documentation"}
        ]
    },
    "DevOps": {
        "difficulty": "intermediate",
        "prerequisites": ["Web Development"],
        "estimated_hours": 40,
        "resources": [
            {"name": "Docker Tutorial", "url": "https://docs.docker.com/get-started/", "type": "Tutorial"},
            {"name": "AWS Free Tier", "url": "https://aws.amazon.com/free/", "type": "Cloud Platform"}
        ]
    },
    "JavaScript": {
        "difficulty": "beginner",
        "prerequisites": [],
        "estimated_hours": 35,
        "resources": [
            {"name": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "type": "Documentation"},
            {"name": "Eloquent JavaScript", "url": "https://eloquentjavascript.net/", "type": "Book"}
        ]
    },
    "React": {
        "difficulty": "intermediate",
        "prerequisites": ["JavaScript"],
        "estimated_hours": 45,
        "resources": [
            {"name": "React Official Tutorial", "url": "https://react.dev/learn", "type": "Tutorial"},
            {"name": "React Documentation", "url": "https://react.dev/reference/react", "type": "Documentation"}
        ]
    },
    "Node.js": {
        "difficulty": "intermediate",
        "prerequisites": ["JavaScript"],
        "estimated_hours": 40,
        "resources": [
            {"name": "Node.js Documentation", "url": "https://nodejs.org/docs/", "type": "Documentation"},
            {"name": "Express.js Guide", "url": "https://expressjs.com/", "type": "Framework Guide"}
        ]
    },
    "Data Analysis": {
        "difficulty": "intermediate",
        "prerequisites": ["Python Programming"],
        "estimated_hours": 50,
        "resources": [
            {"name": "Pandas Documentation", "url": "https://pandas.pydata.org/docs/", "type": "Documentation"},
            {"name": "DataCamp Python Course", "url": "https://www.datacamp.com/courses/intro-to-python-for-data-science", "type": "Online Course"}
        ]
    },
    "Statistics": {
        "difficulty": "intermediate",
        "prerequisites": ["Python Programming"],
        "estimated_hours": 45,
        "resources": [
            {"name": "Statistics with Python", "url": "https://docs.scipy.org/doc/scipy/reference/stats.html", "type": "Documentation"},
            {"name": "Khan Academy Statistics", "url": "https://www.khanacademy.org/math/statistics-probability", "type": "Online Course"}
        ]
    }
}

# Industry trend data and market demand (2024-2025 trends)
INDUSTRY_TRENDS = {
    "Python Programming": {
        "market_demand": 95,
        "salary_range": "60k-150k",
        "growth_rate": 25,
        "trend": "rising",
        "industry_focus": ["AI/ML", "Data Science", "Web Development", "Automation"]
    },
    "Machine Learning Basics": {
        "market_demand": 90,
        "salary_range": "80k-200k",
        "growth_rate": 35,
        "trend": "rising",
        "industry_focus": ["AI/ML", "Data Science", "Finance", "Healthcare"]
    },
    "Deep Learning": {
        "market_demand": 85,
        "salary_range": "100k-250k",
        "growth_rate": 40,
        "trend": "rising",
        "industry_focus": ["AI/ML", "Computer Vision", "NLP", "Robotics"]
    },
    "Data Analysis": {
        "market_demand": 88,
        "salary_range": "70k-180k",
        "growth_rate": 30,
        "trend": "rising",
        "industry_focus": ["Business Intelligence", "Finance", "Marketing", "Healthcare"]
    },
    "Web Development": {
        "market_demand": 82,
        "salary_range": "65k-160k",
        "growth_rate": 20,
        "trend": "stable",
        "industry_focus": ["E-commerce", "SaaS", "Digital Marketing", "Education"]
    },
    "React": {
        "market_demand": 88,
        "salary_range": "70k-180k",
        "growth_rate": 25,
        "trend": "rising",
        "industry_focus": ["Frontend Development", "Mobile Apps", "Web Applications"]
    },
    "DevOps": {
        "market_demand": 92,
        "salary_range": "80k-200k",
        "growth_rate": 30,
        "trend": "rising",
        "industry_focus": ["Cloud Computing", "CI/CD", "Infrastructure", "Security"]
    },
    "JavaScript": {
        "market_demand": 85,
        "salary_range": "60k-150k",
        "growth_rate": 18,
        "trend": "stable",
        "industry_focus": ["Web Development", "Mobile Apps", "Desktop Apps"]
    },
    "Database Design": {
        "market_demand": 78,
        "salary_range": "65k-160k",
        "growth_rate": 22,
        "trend": "stable",
        "industry_focus": ["Data Engineering", "Backend Development", "Business Intelligence"]
    },
    "Statistics": {
        "market_demand": 75,
        "salary_range": "70k-180k",
        "growth_rate": 28,
        "trend": "rising",
        "industry_focus": ["Data Science", "Research", "Finance", "Healthcare"]
    }
}

# Emerging skills and technologies (2024-2025)
EMERGING_SKILLS = {
    "AI/ML Engineering": {
        "trend_score": 95,
        "market_impact": "High",
        "description": "Combining ML, software engineering, and MLOps",
        "related_skills": ["Machine Learning Basics", "Deep Learning", "DevOps"]
    },
    "Cloud Native Development": {
        "trend_score": 90,
        "market_impact": "High",
        "description": "Building applications for cloud environments",
        "related_skills": ["DevOps", "Web Development", "Database Design"]
    },
    "Data Engineering": {
        "trend_score": 88,
        "market_impact": "High",
        "description": "Building data pipelines and infrastructure",
        "related_skills": ["Data Analysis", "Database Design", "Python Programming"]
    },
    "Cybersecurity": {
        "trend_score": 92,
        "market_impact": "Critical",
        "description": "Protecting systems and data from threats",
        "related_skills": ["DevOps", "Web Development", "Database Design"]
    },
    "Blockchain Development": {
        "trend_score": 75,
        "market_impact": "Medium",
        "description": "Building decentralized applications",
        "related_skills": ["Web Development", "JavaScript", "Database Design"]
    }
}

# Goal to skill mapping
GOAL_SKILL_MAPPING = {
    "Data Scientist": ["Python Programming", "Data Structures", "Algorithms", "Machine Learning Basics", "Deep Learning", "Data Analysis", "Statistics"],
    "Web Developer": ["Python Programming", "Web Development", "Database Design", "DevOps", "JavaScript", "React", "Node.js"],
    "Software Engineer": ["Python Programming", "Data Structures", "Algorithms", "Web Development", "JavaScript"],
    "ML Engineer": ["Python Programming", "Data Structures", "Algorithms", "Machine Learning Basics", "Deep Learning", "Statistics"],
    "Full Stack Developer": ["Python Programming", "Web Development", "Database Design", "DevOps", "JavaScript", "React", "Node.js"],
    "Frontend Developer": ["JavaScript", "React", "Web Development"],
    "Backend Developer": ["Python Programming", "Web Development", "Database Design", "Node.js"],
    "Custom Goal": []
}

class RoadmapForm(FlaskForm):
    goal = SelectField('What is your learning goal?', 
                      choices=[(k, k) for k in GOAL_SKILL_MAPPING.keys()],
                      validators=[DataRequired()])
    custom_goal = StringField('Describe your custom goal (if selected above)')
    hours_per_week = IntegerField('How many hours can you study per week?', 
                                 validators=[DataRequired(), NumberRange(min=1, max=40)])
    target_duration_weeks = IntegerField('Target duration in weeks (optional)', 
                                       validators=[NumberRange(min=1, max=104)])
    current_skills = TextAreaField('What skills do you already have? (optional)')
    learning_style = SelectField('Preferred learning style', 
                                choices=[('visual', 'Visual (Videos, Diagrams)'), 
                                        ('hands-on', 'Hands-on (Projects, Practice)'),
                                        ('theoretical', 'Theoretical (Books, Documentation)'),
                                        ('mixed', 'Mixed Approach')],
                                default='mixed')
    submit = SubmitField('Generate Roadmap')

def get_gemini_recommendations(custom_goal, current_skills, learning_style, hours_per_week):
    """Use Gemini API to generate personalized skill recommendations"""
    if not model:
        return None
    
    try:
        prompt = f"""
        You are an expert learning path advisor. Based on the following information, recommend specific skills to learn:

        Goal: {custom_goal}
        Current Skills: {current_skills if current_skills else 'None'}
        Learning Style: {learning_style}
        Available Time: {hours_per_week} hours per week

        Available skills in our system:
        {', '.join(SKILL_GRAPH.keys())}

        Please provide:
        1. A list of 3-6 specific skills from the available skills above
        2. Brief reasoning for each skill choice
        3. Estimated total learning time in hours

        Format your response as JSON:
        {{
            "skills": ["skill1", "skill2", "skill3"],
            "reasoning": "Brief explanation of the skill selection",
            "estimated_hours": 120
        }}

        Only include skills that exist in the available skills list.
        """

        response = model.generate_content(prompt)
        
        # Try to parse JSON response
        try:
            # Extract JSON from response text
            response_text = response.text
            # Find JSON content between curly braces
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = response_text[start:end]
                result = json.loads(json_str)
                return result
        except json.JSONDecodeError:
            # Fallback: extract skills from text
            skills = []
            for skill in SKILL_GRAPH.keys():
                if skill.lower() in response.text.lower():
                    skills.append(skill)
                    if len(skills) >= 4:  # Limit to 4 skills
                        break
            
            if skills:
                return {
                    "skills": skills,
                    "reasoning": "AI-generated recommendations based on your goal",
                    "estimated_hours": sum(SKILL_GRAPH[skill]["estimated_hours"] for skill in skills)
                }
        
        return None
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None

def get_prerequisite_order(skills):
    """Arrange skills in prerequisite order"""
    ordered_skills = []
    visited = set()
    
    def visit(skill):
        if skill in visited:
            return
        visited.add(skill)
        
        # Add prerequisites first
        for prereq in SKILL_GRAPH[skill]["prerequisites"]:
            if prereq in skills:
                visit(prereq)
        
        ordered_skills.append(skill)
    
    for skill in skills:
        if skill not in visited:
            visit(skill)
    
    return ordered_skills

def create_weekly_schedule(skills, hours_per_week, target_weeks=None):
    """Create weekly schedule based on skill difficulty and time constraints"""
    ordered_skills = get_prerequisite_order(skills)
    
    if target_weeks:
        # Distribute skills across target weeks
        weeks = [[] for _ in range(target_weeks)]
        skill_index = 0
        
        for week in range(target_weeks):
            if skill_index >= len(ordered_skills):
                break
            weeks[week].append(ordered_skills[skill_index])
            skill_index += 1
        
        return weeks
    else:
        # Calculate optimal weeks based on hours per week
        total_hours = sum(SKILL_GRAPH[skill]["estimated_hours"] for skill in ordered_skills)
        estimated_weeks = max(1, total_hours // hours_per_week)
        
        weeks = [[] for _ in range(estimated_weeks)]
        skill_index = 0
        
        for week in range(estimated_weeks):
            if skill_index >= len(ordered_skills):
                break
            weeks[week].append(ordered_skills[skill_index])
            skill_index += 1
        
        return weeks

def create_skill_dependency_graph(skills):
    """Create a D3.js compatible skill dependency graph"""
    nodes = []
    links = []
    
    for skill in skills:
        skill_info = SKILL_GRAPH[skill]
        nodes.append({
            "id": skill,
            "group": skill_info["difficulty"],
            "hours": skill_info["estimated_hours"],
            "market_demand": INDUSTRY_TRENDS.get(skill, {}).get("market_demand", 70)
        })
        
        for prereq in skill_info["prerequisites"]:
            if prereq in skills:
                links.append({
                    "source": prereq,
                    "target": skill,
                    "value": 1
                })
    
    return {"nodes": nodes, "links": links}

def create_market_demand_chart(skills):
    """Create a market demand comparison chart"""
    skill_data = []
    for skill in skills:
        if skill in INDUSTRY_TRENDS:
            trend = INDUSTRY_TRENDS[skill]
            skill_data.append({
                "skill": skill,
                "market_demand": trend["market_demand"],
                "growth_rate": trend["growth_rate"],
                "salary_range": trend["salary_range"],
                "trend": trend["trend"]
            })
    
    if not skill_data:
        return None
    
    df = pd.DataFrame(skill_data)
    
    # Create bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=[item["skill"] for item in skill_data],
        y=[item["market_demand"] for item in skill_data],
        name="Market Demand",
        marker_color='rgba(102, 126, 234, 0.8)',
        text=[f"{item['market_demand']}%" for item in skill_data],
        textposition='auto'
    ))
    
    fig.add_trace(go.Bar(
        x=[item["skill"] for item in skill_data],
        y=[item["growth_rate"] for item in skill_data],
        name="Growth Rate",
        marker_color='rgba(118, 75, 162, 0.8)',
        text=[f"{item['growth_rate']}%" for item in skill_data],
        textposition='auto'
    ))
    
    fig.update_layout(
        title="Market Demand vs Growth Rate by Skill",
        xaxis_title="Skills",
        yaxis_title="Percentage",
        barmode='group',
        height=500,
        showlegend=True
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_learning_progress_chart(skills, hours_per_week):
    """Create a learning progress timeline chart"""
    ordered_skills = get_prerequisite_order(skills)
    cumulative_hours = 0
    timeline_data = []
    
    for skill in ordered_skills:
        skill_hours = SKILL_GRAPH[skill]["estimated_hours"]
        cumulative_hours += skill_hours
        weeks_needed = skill_hours / hours_per_week
        
        timeline_data.append({
            "skill": skill,
            "hours": skill_hours,
            "cumulative_hours": cumulative_hours,
            "weeks_needed": weeks_needed,
            "difficulty": SKILL_GRAPH[skill]["difficulty"]
        })
    
    df = pd.DataFrame(timeline_data)
    
    # Create timeline chart
    fig = go.Figure()
    
    colors = {"beginner": "#28a745", "intermediate": "#ffc107", "advanced": "#dc3545"}
    
    for difficulty in ["beginner", "intermediate", "advanced"]:
        difficulty_data = df[df["difficulty"] == difficulty]
        if not difficulty_data.empty:
            fig.add_trace(go.Scatter(
                x=difficulty_data["cumulative_hours"],
                y=difficulty_data["skill"],
                mode='markers+text',
                name=f"{difficulty.title()} Skills",
                marker=dict(
                    size=15,
                    color=colors[difficulty],
                    symbol='circle'
                ),
                text=difficulty_data["skill"],
                textposition="middle right",
                hovertemplate="<b>%{y}</b><br>" +
                            "Hours: %{x}<br>" +
                            "Difficulty: " + difficulty +
                            "<extra></extra>"
            ))
    
    fig.update_layout(
        title="Learning Timeline - Skills by Difficulty",
        xaxis_title="Cumulative Hours",
        yaxis_title="Skills",
        height=600,
        showlegend=True,
        hovermode='closest'
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_skill_heatmap(skills):
    """Create a skill difficulty and market demand heatmap"""
    skill_data = []
    for skill in skills:
        if skill in INDUSTRY_TRENDS:
            skill_data.append({
                "skill": skill,
                "difficulty": SKILL_GRAPH[skill]["difficulty"],
                "market_demand": INDUSTRY_TRENDS[skill]["market_demand"],
                "hours": SKILL_GRAPH[skill]["estimated_hours"]
            })
    
    if not skill_data:
        return None
    
    df = pd.DataFrame(skill_data)
    
    # Create heatmap
    difficulty_order = ["beginner", "intermediate", "advanced"]
    df["difficulty"] = pd.Categorical(df["difficulty"], categories=difficulty_order, ordered=True)
    df = df.sort_values("difficulty")
    
    fig = go.Figure(data=go.Heatmap(
        z=[[item["market_demand"] for item in skill_data]],
        x=[item["skill"] for item in skill_data],
        y=["Market Demand"],
        colorscale='Viridis',
        text=[[f"{item['market_demand']}%" for item in skill_data]],
        texttemplate="%{text}",
        textfont={"size": 12},
        hovertemplate="<b>%{x}</b><br>" +
                    "Market Demand: %{z}%<br>" +
                    "Difficulty: " + [item["difficulty"] for item in skill_data][0] +
                    "<extra></extra>"
    ))
    
    fig.update_layout(
        title="Skill Market Demand Heatmap",
        xaxis_title="Skills",
        yaxis_title="Metrics",
        height=400,
        yaxis=dict(showticklabels=False)
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_industry_trend_analysis():
    """Create industry trend analysis charts"""
    # Market demand by industry focus
    industry_data = {}
    for skill, trend in INDUSTRY_TRENDS.items():
        for industry in trend["industry_focus"]:
            if industry not in industry_data:
                industry_data[industry] = []
            industry_data[industry].append(trend["market_demand"])
    
    industry_avg = {industry: np.mean(demands) for industry, demands in industry_data.items()}
    
    # Create industry trend chart
    fig = go.Figure(data=[
        go.Bar(
            x=list(industry_avg.keys()),
            y=list(industry_avg.values()),
            marker_color='rgba(102, 126, 234, 0.8)',
            text=[f"{val:.1f}%" for val in industry_avg.values()],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title="Average Market Demand by Industry Focus",
        xaxis_title="Industry",
        yaxis_title="Average Market Demand (%)",
        height=500
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

def create_emerging_skills_chart():
    """Create emerging skills trend chart"""
    skills = list(EMERGING_SKILLS.keys())
    trend_scores = [EMERGING_SKILLS[skill]["trend_score"] for skill in skills]
    market_impacts = [EMERGING_SKILLS[skill]["market_impact"] for skill in skills]
    
    # Color coding for market impact
    impact_colors = {"High": "#28a745", "Critical": "#dc3545", "Medium": "#ffc107"}
    colors = [impact_colors[impact] for impact in market_impacts]
    
    fig = go.Figure(data=[
        go.Bar(
            x=skills,
            y=trend_scores,
            marker_color=colors,
            text=[f"{score}%" for score in trend_scores],
            textposition='auto',
            hovertemplate="<b>%{x}</b><br>" +
                        "Trend Score: %{y}%<br>" +
                        "Market Impact: " + [EMERGING_SKILLS[skill]["market_impact"] for skill in skills][0] +
                        "<extra></extra>"
        )
    ])
    
    fig.update_layout(
        title="Emerging Skills Trend Analysis (2024-2025)",
        xaxis_title="Skills",
        yaxis_title="Trend Score (%)",
        height=500
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

@app.route('/', methods=['GET', 'POST'])
def index():
    form = RoadmapForm()
    roadmap = None
    gemini_recommendations = None
    
    if form.validate_on_submit():
        goal = form.goal.data
        hours_per_week = form.hours_per_week.data
        target_weeks = form.target_duration_weeks.data if form.target_duration_weeks.data else None
        current_skills = form.current_skills.data
        learning_style = form.learning_style.data
        
        if goal == "Custom Goal":
            # Use Gemini API for custom goal recommendations
            custom_goal = form.custom_goal.data
            gemini_recommendations = get_gemini_recommendations(
                custom_goal, current_skills, learning_style, hours_per_week
            )
            
            if gemini_recommendations and gemini_recommendations.get('skills'):
                skills = gemini_recommendations['skills']
            else:
                # Fallback to basic skills if Gemini fails
                skills = ["Python Programming", "Data Structures", "Web Development"]
        else:
            skills = GOAL_SKILL_MAPPING[goal]
        
        weekly_schedule = create_weekly_schedule(skills, hours_per_week, target_weeks)
        
        roadmap = {
            'goal': goal,
            'skills': skills,
            'hours_per_week': hours_per_week,
            'weekly_schedule': weekly_schedule,
            'total_weeks': len(weekly_schedule),
            'skill_details': {skill: SKILL_GRAPH[skill] for skill in skills},
            'gemini_recommendations': gemini_recommendations,
            'current_skills': current_skills,
            'learning_style': learning_style
        }
        
        # Add visualization data
        roadmap['dependency_graph'] = create_skill_dependency_graph(skills)
        roadmap['market_demand_chart'] = create_market_demand_chart(skills)
        roadmap['learning_progress_chart'] = create_learning_progress_chart(skills, hours_per_week)
        roadmap['skill_heatmap'] = create_skill_heatmap(skills)
        roadmap['industry_trends'] = INDUSTRY_TRENDS
        roadmap['emerging_skills'] = EMERGING_SKILLS
    
    return render_template('index.html', form=form, roadmap=roadmap, skill_graph=SKILL_GRAPH)

@app.route('/export/json')
def export_json():
    """Export roadmap as JSON"""
    roadmap_data = request.args.get('roadmap')
    if roadmap_data:
        roadmap = json.loads(roadmap_data)
        response = jsonify(roadmap)
        response.headers['Content-Disposition'] = f'attachment; filename=roadmap_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        return response
    return jsonify({'error': 'No roadmap data provided'})

@app.route('/export/csv')
def export_csv():
    """Export roadmap as CSV"""
    roadmap_data = request.args.get('roadmap')
    if roadmap_data:
        roadmap = json.loads(roadmap_data)
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Week', 'Skills', 'Difficulty', 'Estimated Hours', 'Resources'])
        
        # Write weekly data
        for week_num, week_skills in enumerate(roadmap['weekly_schedule'], 1):
            for skill in week_skills:
                skill_info = roadmap['skill_details'][skill]
                resources = '; '.join([f"{r['name']} ({r['type']})" for r in skill_info['resources']])
                writer.writerow([
                    f"Week {week_num}",
                    skill,
                    skill_info['difficulty'],
                    skill_info['estimated_hours'],
                    resources
                ])
        
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'roadmap_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    
    return jsonify({'error': 'No roadmap data provided'})

@app.route('/api/industry-trends')
def get_industry_trends():
    """Get industry trends data"""
    return jsonify({
        'trends': INDUSTRY_TRENDS,
        'emerging_skills': EMERGING_SKILLS,
        'industry_analysis': json.loads(create_industry_trend_analysis()),
        'emerging_skills_chart': json.loads(create_emerging_skills_chart())
    })

@app.route('/api/skill-analysis/<skill_name>')
def get_skill_analysis(skill_name):
    """Get detailed analysis for a specific skill"""
    if skill_name in SKILL_GRAPH and skill_name in INDUSTRY_TRENDS:
        return jsonify({
            'skill_info': SKILL_GRAPH[skill_name],
            'market_trends': INDUSTRY_TRENDS[skill_name],
            'related_skills': SKILL_GRAPH[skill_name]['prerequisites']
        })
    return jsonify({'error': 'Skill not found'}), 404

@app.route('/api/roadmap-visualization')
def get_roadmap_visualization():
    """Get roadmap visualization data"""
    roadmap_data = request.args.get('roadmap')
    if roadmap_data:
        roadmap = json.loads(roadmap_data)
        skills = roadmap.get('skills', [])
        hours_per_week = roadmap.get('hours_per_week', 10)
        
        return jsonify({
            'dependency_graph': create_skill_dependency_graph(skills),
            'market_demand_chart': create_market_demand_chart(skills),
            'learning_progress_chart': create_learning_progress_chart(skills, hours_per_week),
            'skill_heatmap': create_skill_heatmap(skills)
        })
    return jsonify({'error': 'No roadmap data provided'})

@app.route('/api/market-insights')
def get_market_insights():
    """Get market insights and recommendations"""
    # Analyze current market trends
    high_demand_skills = [skill for skill, trend in INDUSTRY_TRENDS.items() 
                         if trend['market_demand'] >= 85]
    fast_growing_skills = [skill for skill, trend in INDUSTRY_TRENDS.items() 
                          if trend['growth_rate'] >= 30]
    
    return jsonify({
        'high_demand_skills': high_demand_skills,
        'fast_growing_skills': fast_growing_skills,
        'emerging_technologies': list(EMERGING_SKILLS.keys()),
        'industry_analysis': json.loads(create_industry_trend_analysis()),
        'recommendations': {
            'immediate_focus': high_demand_skills[:3],
            'future_proofing': fast_growing_skills[:3],
            'emerging_opportunities': list(EMERGING_SKILLS.keys())[:3]
        }
    })

if __name__ == '__main__':
    app.run(debug=DEBUG, host=HOST, port=PORT)
