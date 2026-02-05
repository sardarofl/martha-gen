# 🎓 AV Training Master Course Library

A unified, expandable website that consolidates all AV systems training courses into one professional learning platform.

---

## 📍 Access Information

**Server Status:** ✅ All courses running  
**Master Port:** 9000  
**Individual Ports:** 9003 (Audio), 9004 (Video), 9005 (LED)

### Access URLs:
- **Master Library:** http://localhost:9000
- **Audio Systems:** http://localhost:9003
- **Matrix Video:** http://localhost:9004
- **LED Displays:** http://localhost:9005

---

## 🎯 What This Is

A **master expandable website** that provides:
- **Unified navigation** across all three courses
- **Cross-course integration** showing how audio, video, and LED systems work together
- **Learning paths** for different career tracks
- **Professional formatting** with consistent styling
- **Server status monitoring** for all course servers

---

## 📚 Course Library

### 🎵 Audio Systems Course (Port 9003)
**9 Stages** - From mic-level basics to Dante networking & 500-person venue design
- Stage 1-3: Fundamentals (signal levels, mixing, amplification)
- Stage 4-5: Distribution (zones, matrix switching)
- Stage 6: DSP Processing (EQ, AEC, dynamics)
- Stage 7-8: Dante & Networked Audio
- Stage 9: Capstone - Corporate HQ ($250K system design)

### 📺 Matrix Video Switching Course (Port 9004)
**10 Modules** - HDMI, extension, matrix switching, video walls, LED processing, AV over IP
- Modules 1-2: Signal Basics & Extension
- Modules 3-4: Distribution & Matrix Switching
- Modules 5-6: Scaling & Video Walls
- Module 7: LED Processing Flow
- Modules 8-9: Video Over IP & Control Systems
- Module 10: System Design (Small Room + Board Room examples)

### 💡 LED Displays Course (Port 9005)
**13 Sections** - SMD, COB, GOB, pixel pitch, transparent LEDs, rental staging
- Sections 1-4: Applications (digital signage, venues, interactive)
- Sections 5-6: Creative Displays (transparent, rental)
- Sections 7-11: Package Technology (SMD, DIP, COB, GOB)
- Sections 12-13: Pixel Pitch & Decision Matrix

---

## 🎨 Features

### Unified Navigation
- **Collapsible categories** for each course
- **Progress tracking** across all courses
- **Server status** monitoring
- **Keyboard navigation** (arrow keys)

### Learning Paths
- **Audio Engineer** path
- **Video Engineer** path
- **LED Display Specialist** path
- **Systems Integrator** path (complete cross-course)

### Cross-Course Integration
- **Integration Map** - Visual diagram showing how all three domains connect
- **Audio-Video Integration** - Lip sync, DSP, HDMI audio
- **Video-LED Integration** - Processors, canvas, NVX distribution
- **Audio-LED Integration** - Sound-reactive, zone matching

### Career Development
- **Career paths** with required skills
- **Certification recommendations** (Dante, Q-SYS, Crestron, CTS)
- **Salary ranges** for different roles

---

## 🚀 Quick Start

### Start All Servers
```bash
cd /home/ubuntu/clawd/courses-master
./start-all.sh
```

### Access the Master Library
```
http://localhost:9000
```

### Access Individual Courses
- Audio: http://localhost:9003
- Video: http://localhost:9004
- LED: http://localhost:9005

---

## 📊 Content Statistics

| Course | Stages/Modules | Lines of Code | Diagrams |
|--------|---------------|---------------|-----------|
| Audio Systems | 9 Stages | 3,400+ | 40+ |
| Matrix Video | 10 Modules | 8,000+ | 50+ |
| LED Displays | 13 Sections | 4,000+ | 30+ |
| **Master Library** | **32+ Sections** | **16,000+** | **120+** |

---

## 🎯 Learning Path Recommendations

### Audio Engineer
1. Audio Stage 1-3: Fundamentals
2. Audio Stage 4-5: Distribution
3. Audio Stage 6: DSP Processing
4. Audio Stage 7-8: Dante & Networks
5. Audio Stage 9: Capstone

### Video Engineer
1. Matrix Modules 1-2: Signal Basics
2. Matrix Modules 3-4: Switching
3. Matrix Modules 5-6: Scaling & Walls
4. Matrix Modules 7-8: LED & IP Video
5. Matrix Module 10: System Design

### LED Display Specialist
1. LED Sections 1-4: Applications
2. LED Sections 5-6: Creative Displays
3. LED Sections 7-11: Technology
4. LED Section 12: Pixel Pitch
5. Matrix Module 7: LED Processing

### Systems Integrator (Complete)
1. Audio 1-3 + Matrix 1-2
2. Audio 4-5 + Matrix 4
3. Audio 6 + Matrix 5-6
4. Audio 7-8 + Matrix 8
5. Audio 9 + Matrix 10

---

## 📁 File Structure

```
/home/ubuntu/clawd/
├── courses-master/           # Master unified website
│   ├── index.html          # Main entry point
│   ├── styles.css          # Unified styling
│   ├── script.js           # Navigation & interactivity
│   └── start-all.sh        # Server startup script
│
├── audio-course/            # Audio Systems (Port 9003)
│   ├── index.html
│   ├── styles.css
│   └── ...
│
├── matrix-course/           # Matrix Video (Port 9004)
│   ├── index.html
│   ├── styles.css
│   └── ...
│
└── led-course/             # LED Displays (Port 9005)
    ├── index.html
    ├── styles.css
    └── ...
```

---

## 🔧 Technical Stack

### Master Library
- **HTML5** - Semantic markup
- **CSS3** - Custom styling with CSS Grid, Flexbox, animations
- **JavaScript** - Vanilla JS for navigation, progress tracking
- **Python** - Simple HTTP server

### Individual Courses
- Same technology stack as above
- Modular section-based architecture
- SVG diagrams for all signal flows
- Responsive design for all devices

---

## 🎓 Certification Paths

| Role | Recommended Certifications |
|------|-------------------------|
| Audio Engineer | Dante Level 1-3, Q-SYS Level 1-2, CTS |
| Video Engineer | SDVoE, Crestron NVX, CTS |
| LED Specialist | NovaStar Certified, Brompton Certified |
| Systems Integrator | CTS, Dante Level 3, Crestron 4-Series |

---

## 💰 Salary Ranges (US 2024)

| Role | Entry | Mid | Senior |
|------|-------|-----|--------|
| Audio Engineer | $45-60K | $65-85K | $90-120K |
| Video Engineer | $50-65K | $70-90K | $95-130K |
| LED Specialist | $55-70K | $75-95K | $100-140K |
| Systems Integrator | $50-65K | $75-100K | $105-150K+ |

---

## 🚀 Future Enhancements

Potential additions:
- [ ] Interactive quizzes per section
- [ ] Equipment database with specs
- [ ] System design calculator tools
- [ ] Video demonstrations
- [ ] Downloadable PDFs
- [ ] Dark mode toggle
- [ ] Multi-language support
- [ ] Student progress dashboard
- [ ] Certificate generation

---

## 📞 Support

For questions about AV systems:
- Refer to manufacturer documentation
- Join professional communities (AVNation, r/livesound)
- Consider industry certifications

---

## 🎉 Achievement Unlocked!

✅ **3 Complete Courses** - Unified in one master library  
✅ **32+ Learning Modules** - Comprehensive coverage  
✅ **120+ Professional Diagrams** - Visual learning  
✅ **Real-World Budgets** - Including $250K+ systems  
✅ **Cross-Course Integration** - Complete systems thinking  
✅ **Career Development** - Paths and certifications  

---

**All servers are running! Access the master library at:**

## http://localhost:9000

---

*Last Updated: January 29, 2026*  
*Version: 2.0*  
*Status: All Courses Online ✅*
