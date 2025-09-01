# 🚀 AI Roadmap Planner - Industry Trends & Visualizations

A comprehensive, AI-powered learning roadmap planner that combines personalized skill recommendations with industry trend analysis and interactive visualizations. Built with Flask, Plotly, D3.js, and modern web technologies.


## ✨ Features

### 🎯 **AI-Powered Learning Paths**
- **Gemini AI Integration**: Personalized skill recommendations using Google's Gemini AI
- **Custom Goal Support**: Define your own learning objectives with AI guidance
- **Prerequisite Mapping**: Intelligent skill dependency ordering
- **Adaptive Scheduling**: Dynamic weekly planning based on your time availability

### 📊 **Interactive Visualizations**
- **Skill Dependency Graphs**: Interactive network diagrams showing skill relationships
- **Market Demand Charts**: Real-time industry demand analysis with Plotly
- **Learning Timeline**: Visual progress tracking with difficulty-based color coding
- **Skill Heatmaps**: Market demand visualization by skill difficulty
- **Industry Trend Analysis**: Comprehensive market insights and growth projections

### 🏭 **Industry Intelligence**
- **Real-time Market Data**: Current demand levels for 15+ technical skills
- **Growth Rate Analysis**: Skills with highest growth potential (2024-2025)
- **Salary Range Insights**: Industry-standard compensation data
- **Emerging Technology Tracking**: AI/ML, Cloud Native, Cybersecurity trends
- **Industry Focus Mapping**: Skills by sector (AI/ML, Finance, Healthcare, etc.)

### 🎨 **Modern User Experience**
- **Responsive Design**: Mobile-first, adaptive interface
- **Interactive Elements**: Hover effects, animations, and smooth transitions
- **Tabbed Navigation**: Organized visualization sections
- **Real-time Updates**: Dynamic content loading and API integration
- **Export Functionality**: JSON and CSV roadmap exports

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Flask 2.3+
- Modern web browser with JavaScript enabled

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ARP
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp env_template.txt .env
   # Edit .env with your Gemini API key
   ```

4. **Run the application**
   ```bash
   python app.py
   # Or use the batch file on Windows
   start_app.bat
   ```

5. **Open your browser**
   ```
   http://localhost:5000
   ```

## 📊 Visualization Features

### 1. **Skill Dependency Network Graph**
- **Technology**: D3.js with force-directed layout
- **Features**: 
  - Interactive node dragging and zooming
  - Color-coded difficulty levels
  - Market demand indicators
  - Prerequisite relationship visualization
- **Use Case**: Understanding skill learning order and dependencies

### 2. **Market Demand Analysis Charts**
- **Technology**: Plotly.js with responsive design
- **Features**:
  - Side-by-side market demand vs. growth rate
  - Interactive tooltips with detailed information
  - Responsive chart sizing
  - Export capabilities
- **Use Case**: Making informed decisions about skill priorities

### 3. **Learning Progress Timeline**
- **Technology**: Plotly.js scatter plots with custom styling
- **Features**:
  - Cumulative hours tracking
  - Difficulty-based color coding
  - Interactive skill information
  - Progress visualization
- **Use Case**: Planning and tracking learning milestones

### 4. **Skill Market Demand Heatmap**
- **Technology**: Plotly.js heatmaps with custom color scales
- **Features**:
  - Market demand intensity visualization
  - Difficulty level organization
  - Interactive hover information
  - Responsive design
- **Use Case**: Quick assessment of skill market value

## 🏭 Industry Trends & Market Data

### **High-Demand Skills (≥85% Market Demand)**
- **Python Programming**: 95% demand, 25% growth
- **Machine Learning Basics**: 90% demand, 35% growth
- **DevOps**: 92% demand, 30% growth
- **Deep Learning**: 85% demand, 40% growth

### **Fast-Growing Skills (≥30% Growth Rate)**
- **Deep Learning**: 40% growth rate
- **Machine Learning Basics**: 35% growth rate
- **Data Analysis**: 30% growth rate
- **DevOps**: 30% growth rate

### **Emerging Technologies (2024-2025)**
- **AI/ML Engineering**: 95% trend score, High market impact
- **Cloud Native Development**: 90% trend score, High market impact
- **Data Engineering**: 88% trend score, High market impact
- **Cybersecurity**: 92% trend score, Critical market impact

## 🔌 API Endpoints

### **Core Endpoints**
- `GET /` - Main application interface
- `POST /` - Form submission and roadmap generation
- `GET /export/json` - Export roadmap as JSON
- `GET /export/csv` - Export roadmap as CSV

### **Visualization APIs**
- `GET /api/industry-trends` - Industry trends and emerging skills data
- `GET /api/skill-analysis/<skill_name>` - Detailed skill analysis
- `GET /api/roadmap-visualization` - Roadmap visualization data
- `GET /api/market-insights` - Market insights and recommendations

### **API Response Examples**

#### Industry Trends
```json
{
  "trends": {
    "Python Programming": {
      "market_demand": 95,
      "salary_range": "60k-150k",
      "growth_rate": 25,
      "trend": "rising",
      "industry_focus": ["AI/ML", "Data Science", "Web Development"]
    }
  },
  "emerging_skills": {
    "AI/ML Engineering": {
      "trend_score": 95,
      "market_impact": "High",
      "description": "Combining ML, software engineering, and MLOps"
    }
  }
}
```

#### Roadmap Visualization
```json
{
  "dependency_graph": {
    "nodes": [
      {
        "id": "Python Programming",
        "group": "beginner",
        "hours": 40,
        "market_demand": 95
      }
    ],
    "links": [
      {
        "source": "Python Programming",
        "target": "Data Structures",
        "value": 1
      }
    ]
  }
}
```

## 🎨 UI Components

### **Responsive Design System**
- **CSS Grid Layouts**: Adaptive card-based design
- **Flexbox Components**: Flexible form and navigation elements
- **CSS Custom Properties**: Consistent color schemes and spacing
- **Media Queries**: Mobile-first responsive breakpoints

### **Interactive Elements**
- **Hover Effects**: Smooth transitions and visual feedback
- **Animation System**: CSS keyframes and transitions
- **Loading States**: Spinners and progress indicators
- **Tab Navigation**: Bootstrap 5 tab system with custom styling

### **Color Scheme**
- **Primary**: Blue gradient (#667eea → #764ba2)
- **Success**: Green gradient (#4facfe → #00f2fe)
- **Warning**: Yellow gradient (#43e97b → #38f9d7)
- **Danger**: Red gradient (#fa709a → #fee140)

## 🧪 Testing & Demo

### **Run Demo Script**
```bash
python demo.py
```

The demo script tests all API endpoints and features:
- Industry trends API
- Market insights API
- Skill analysis API
- Roadmap visualization API
- Form submission functionality

### **Manual Testing**
1. **Form Submission**: Test different learning goals and time constraints
2. **Visualizations**: Navigate between chart tabs and interact with graphs
3. **Responsiveness**: Test on different screen sizes
4. **Export Functions**: Test JSON and CSV export capabilities

## 🔧 Configuration

### **Environment Variables**
```bash
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_flask_secret_key
DEBUG=True
HOST=localhost
PORT=5000
```

### **Customization Options**
- **Skill Graph**: Modify `SKILL_GRAPH` in `app.py`
- **Industry Trends**: Update `INDUSTRY_TRENDS` data
- **Emerging Skills**: Customize `EMERGING_SKILLS` definitions
- **UI Styling**: Modify CSS variables in `templates/index.html`

## 📱 Browser Compatibility

- **Chrome**: 90+ (Full support)
- **Firefox**: 88+ (Full support)
- **Safari**: 14+ (Full support)
- **Edge**: 90+ (Full support)
- **Mobile**: iOS Safari 14+, Chrome Mobile 90+

## 🚀 Deployment

### **Local Development**
```bash
python app.py
```

### **Production Deployment**
```bash
# Using Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using Docker
docker build -t ai-roadmap-planner .
docker run -p 5000:5000 ai-roadmap-planner
```

### **Environment Variables for Production**
```bash
DEBUG=False
HOST=0.0.0.0
SECRET_KEY=your_secure_secret_key
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### **Development Guidelines**
- Follow PEP 8 Python style guidelines
- Add comprehensive docstrings for new functions
- Include error handling for API endpoints
- Test visualizations across different browsers
- Ensure responsive design for mobile devices

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI**: For intelligent skill recommendations
- **Plotly.js**: For interactive chart visualizations
- **D3.js**: For network graph visualizations
- **Bootstrap 5**: For responsive UI components
- **Font Awesome**: For beautiful icons

## 📞 Support

- **Issues**: Report bugs and feature requests on GitHub
- **Documentation**: Check the code comments and API documentation
- **Community**: Join discussions in the project repository

---

**Built with ❤️ for the developer community**

*Transform your learning goals into structured, achievable roadmaps with industry intelligence and beautiful visualizations.*
