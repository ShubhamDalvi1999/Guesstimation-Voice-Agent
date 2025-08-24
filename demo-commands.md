# Guesstimation Analysis - Demo Commands

This document provides examples of voice commands you can use with the Guesstimation Analysis system.

## 🎯 Starting a Guesstimation Analysis

### Basic Estimation Scenarios
- "I want to estimate how many people go to movies in India every month"
- "Let's analyze the market size for electric vehicles in the US"
- "Help me estimate the number of coffee shops in New York City"
- "I need to estimate the total revenue of the smartphone industry"
- "Let's figure out how many people use social media daily"

### Market Analysis
- "Estimate the global market size for renewable energy"
- "How many people work in the tech industry worldwide?"
- "What's the market size for online food delivery?"
- "Estimate the number of electric cars sold last year"

### Population and Demographics
- "How many people live in cities with more than 1 million people?"
- "Estimate the number of students in universities worldwide"
- "How many people travel internationally each year?"
- "What's the population of people who own pets?"

## 📊 Analysis Commands

### During the Conversation
- "Let me think about this step by step"
- "What assumptions should we make?"
- "Can you help me break this down further?"
- "What factors should we consider?"
- "Let's refine our estimate"

### Export and Save
- "Create markdown from this conversation"
- "Export my analysis"
- "Download the markdown file"
- "Save this guesstimation session"
- "Generate a report"

## 📋 Session Management

### View Previous Analyses
- "Show my previous analyses"
- "What sessions do I have?"
- "List my guesstimation sessions"
- "Show me my last analysis"

### Session Control
- "Clear this session"
- "Start a new analysis"
- "Reset the conversation"
- "Begin a fresh guesstimation"

## 🔍 Example Conversation Flow

### Scenario: Movie Attendance in India

**User**: "I want to estimate how many people go to movies in India every month"

**Assistant**: "Great! Let's break this down step by step. What's your starting point?"

**User**: "Well, India has about 1.4 billion people, and maybe 35% live in cities..."

**Assistant**: "Good start! Let's think about the age demographics. What percentage of the urban population would be in the movie-going age range?"

**User**: "I think maybe 60% are between 15 and 65 years old..."

**Assistant**: "Excellent! Now let's think about attendance frequency. How often do people typically go to movies?"

**User**: "Maybe half of them go once a month on average..."

**User**: "Create markdown from this conversation"

**System**: *Generates structured markdown with flow diagram and shows download interface*

## 📈 Advanced Estimation Techniques

### Top-Down Approach
- "Let's start with the total population and work down"
- "Begin with the global market and narrow it down"
- "Start from the biggest number and apply filters"

### Bottom-Up Approach
- "Let's build this up from individual components"
- "Start with a small unit and multiply up"
- "Calculate per capita and then scale"

### Comparison Method
- "Let's compare this to something we know"
- "Use a similar market as a reference point"
- "Find a comparable industry to estimate from"

## 🎯 Confidence and Assumptions

### Expressing Uncertainty
- "I'm not very confident about this number"
- "This is a rough estimate"
- "We should note our assumptions"
- "Let's mark this as low confidence"

### Refining Estimates
- "Can we make this more accurate?"
- "What would make this estimate better?"
- "How can we improve our confidence level?"
- "What additional data would help?"

## 📊 Sample Analysis Output

When you say "Create markdown from this conversation", the system generates:

```markdown
# Guesstimation Analysis: Movie Attendance in India

## Scenario
Estimate how many people go to movies every month and every year in India.

## Conversation Summary
**User**: I want to estimate how many people go to movies in India
**Assistant**: Let's break this down step by step. What's your starting point?
**User**: Well, India has about 1.4 billion people, and maybe 35% live in cities...

## Step-by-Step Analysis

### 1. Total Population
- **Value**: 1.4 billion people
- **Source**: User estimate
- **Confidence**: High

### 2. Urban Population
- **Value**: 35% of total population
- **Calculation**: 1.4B × 0.35 = 490 million
- **Assumption**: Movie theaters primarily in urban areas
- **Confidence**: Medium

## Flow Diagram

```mermaid
graph TD
    A[Total Population: 1.4B] --> B[Urban Population: 35%]
    B --> C[Urban Population: 490M]
    C --> D[Movie-going Age: 15-65]
    D --> E[Target Age Group: 60%]
    E --> F[Potential Audience: 294M]
    F --> G[Monthly Attendance Rate: 50%]
    G --> H[Monthly Attendance: 147M]
    H --> I[Yearly Attendance: 1.76B]
    
    style A fill:#e1f5fe
    style H fill:#c8e6c9
    style I fill:#ffcc02
```

## Final Estimates
- **Monthly Movie Attendance**: 147 million people
- **Yearly Movie Attendance**: 1.76 billion people
- **Overall Confidence Level**: Medium (60%)
```

## 🚀 Tips for Better Estimations

1. **Start Simple**: Begin with basic facts you know
2. **Break It Down**: Divide complex problems into smaller parts
3. **State Assumptions**: Be explicit about your assumptions
4. **Consider Confidence**: Rate your confidence in each estimate
5. **Use References**: Compare to known quantities
6. **Iterate**: Refine your estimates as you go
7. **Document**: Keep track of your reasoning process

## 🎤 Voice Command Best Practices

- Speak clearly and at a normal pace
- Use natural language - don't worry about perfect grammar
- Pause between thoughts to let the system process
- Be specific about numbers and percentages
- Ask for clarification when needed
- Use the export commands when you want to save your work

## 📁 File Download Features

### Automatic Download Trigger
When you say any of these commands, the system will:
1. Generate a structured markdown file
2. Save it to the database with a session ID
3. Show a download interface in the UI
4. Provide a download button for immediate file access

### Download Commands
- "Create markdown from this conversation"
- "Export my analysis"
- "Download the markdown file"
- "Generate a report"

### What You Get
- **Complete conversation transcript**
- **Step-by-step analysis breakdown**
- **Visual flow diagram in Mermaid format**
- **Key assumptions and confidence levels**
- **Final estimates with calculations**
- **Professional formatting ready for sharing**

---

**Happy Guesstimating! 🎯📊**
