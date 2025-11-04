"""
Data Visualization Module for Speech Therapy Progress Monitoring
Provides visual analytics and progress tracking for SLP assessment data
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
import numpy as np

class ProgressVisualizer:
    def __init__(self, data_file: str = "data/mock_data.json"):
        """Initialize the visualizer with the data file path"""
        self.data_file = Path(data_file)
        self.load_data()
        
    def load_data(self):
        """Load data from the JSON file and create DataFrames"""
        with open(self.data_file, 'r') as f:
            data = json.load(f)
            
        # Convert JSON data to DataFrames
        self.students_df = pd.DataFrame(data['students'])
        self.goals_df = pd.DataFrame(data['goals'])
        self.sessions_df = pd.DataFrame(data['sessions'])
        
        # Convert date strings to datetime
        self.sessions_df['session_date'] = pd.to_datetime(self.sessions_df['session_date'])
        self.goals_df['start_date'] = pd.to_datetime(self.goals_df['start_date'])
        
    def plot_student_progress(self, student_id: str, goal_id: int = None):
        """Plot progress over time for a specific student and optionally a specific goal"""
        # Filter sessions for the student
        student_sessions = self.sessions_df[self.sessions_df['student_id'] == student_id]
        
        if goal_id is not None:
            student_sessions = student_sessions[student_sessions['goal_id'] == goal_id]
            goal_info = self.goals_df[self.goals_df['goal_id'] == goal_id].iloc[0]
            title = f"Progress for Goal: {goal_info['description']}"
        else:
            title = f"Overall Progress for Student {student_id}"
        
        # Create the plot
        plt.figure(figsize=(12, 6))
        sns.lineplot(data=student_sessions, x='session_date', y='accuracy_percentage', 
                    hue='goal_id' if goal_id is None else None)
        
        plt.title(title)
        plt.xlabel('Session Date')
        plt.ylabel('Accuracy (%)')
        plt.grid(True, linestyle='--', alpha=0.7)
        
        # Add target accuracy line if showing a specific goal
        if goal_id is not None:
            target = float(goal_info['target_criteria'].split('%')[0])
            plt.axhline(y=target, color='r', linestyle='--', label=f'Target ({target}%)')
            plt.legend()
        
        plt.tight_layout()
        return plt.gcf()
    
    def create_progress_summary(self, student_id: str) -> dict:
        """Create a summary of progress for all goals of a student"""
        student_sessions = self.sessions_df[self.sessions_df['student_id'] == student_id]
        student_goals = self.goals_df[self.goals_df['student_id'] == student_id]
        
        summary = {}
        for _, goal in student_goals.iterrows():
            goal_sessions = student_sessions[student_sessions['goal_id'] == goal['goal_id']]
            
            if len(goal_sessions) < 2:
                continue
                
            # Calculate progress metrics
            initial_accuracy = goal_sessions.iloc[0]['accuracy_percentage']
            current_accuracy = goal_sessions.iloc[-1]['accuracy_percentage']
            average_accuracy = goal_sessions['accuracy_percentage'].mean()
            
            # Extract target accuracy from criteria string
            target_accuracy = float(goal['target_criteria'].split('%')[0])
            
            # Calculate progress towards goal
            progress_pct = (current_accuracy / target_accuracy) * 100
            
            summary[goal['goal_id']] = {
                'goal_type': goal['goal_type'],
                'description': goal['description'],
                'initial_accuracy': initial_accuracy,
                'current_accuracy': current_accuracy,
                'average_accuracy': average_accuracy,
                'target_accuracy': target_accuracy,
                'progress_percentage': min(progress_pct, 100),
                'num_sessions': len(goal_sessions),
                'trend': 'improving' if current_accuracy > initial_accuracy else 'declining'
            }
            
        return summary
    
    def plot_goal_distribution(self):
        """Create a visualization of goal types distribution"""
        plt.figure(figsize=(10, 6))
        goal_counts = self.goals_df['goal_type'].value_counts()
        
        sns.barplot(x=goal_counts.index, y=goal_counts.values)
        plt.title('Distribution of Goal Types')
        plt.xlabel('Goal Type')
        plt.ylabel('Number of Goals')
        plt.xticks(rotation=45)
        plt.tight_layout()
        return plt.gcf()
    
    def plot_accuracy_heatmap(self, student_id: str):
        """Create a heatmap showing accuracy patterns across sessions and goals"""
        student_sessions = self.sessions_df[self.sessions_df['student_id'] == student_id]
        
        # Pivot the data to create a matrix of goals vs sessions
        heatmap_data = student_sessions.pivot(
            index='goal_id',
            columns='session_date',
            values='accuracy_percentage'
        )
        
        plt.figure(figsize=(12, 6))
        sns.heatmap(heatmap_data, cmap='RdYlGn', center=70, vmin=0, vmax=100,
                   cbar_kws={'label': 'Accuracy %'})
        
        plt.title(f'Accuracy Heatmap for Student {student_id}')
        plt.xlabel('Session Date')
        plt.ylabel('Goal ID')
        plt.tight_layout()
        return plt.gcf()
    
    def save_student_report(self, student_id: str, output_dir: str = "reports"):
        """Generate and save a comprehensive report for a student"""
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Get student info
        student_info = self.students_df[self.students_df['student_id'] == student_id].iloc[0]
        report_date = datetime.now().strftime("%Y-%m-%d")
        
        # Create visualizations
        progress_plot = self.plot_student_progress(student_id)
        heatmap_plot = self.plot_accuracy_heatmap(student_id)
        
        # Save plots
        progress_plot.savefig(output_path / f"{student_id}_progress.png")
        heatmap_plot.savefig(output_path / f"{student_id}_heatmap.png")
        plt.close('all')
        
        # Generate progress summary
        summary = self.create_progress_summary(student_id)
        
        # Save summary as JSON
        summary_file = output_path / f"{student_id}_summary.json"
        with open(summary_file, 'w') as f:
            json.dump({
                'student_name': f"{student_info['first_name']} {student_info['last_name']}",
                'grade_level': student_info['grade_level'],
                'report_date': report_date,
                'goals': summary
            }, f, indent=2)
            
        return output_path

    def plot_student_dashboard(self, student_id: str):
        """Create a comprehensive dashboard for a student"""
        student_info = self.students_df[self.students_df['student_id'] == student_id].iloc[0]
        student_name = f"{student_info['first_name']} {student_info['last_name']}"
        
        # Create a figure with a grid of subplots
        fig = plt.figure(figsize=(15, 10))
        gs = fig.add_gridspec(2, 2)
        
        # Progress over time plot
        ax1 = fig.add_subplot(gs[0, :])
        student_sessions = self.sessions_df[self.sessions_df['student_id'] == student_id]
        sns.lineplot(data=student_sessions, x='session_date', y='accuracy_percentage', 
                    hue='goal_id', ax=ax1)
        ax1.set_title(f'Progress Over Time - {student_name}')
        ax1.set_xlabel('Session Date')
        ax1.set_ylabel('Accuracy (%)')
        ax1.grid(True, linestyle='--', alpha=0.7)
        
        # Goal type distribution
        ax2 = fig.add_subplot(gs[1, 0])
        student_goals = self.goals_df[self.goals_df['student_id'] == student_id]
        goal_counts = student_goals['goal_type'].value_counts()
        sns.barplot(x=goal_counts.index, y=goal_counts.values, ax=ax2)
        ax2.set_title('Goal Types')
        ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45)
        
        # Latest session performance
        ax3 = fig.add_subplot(gs[1, 1])
        latest_sessions = student_sessions.sort_values('session_date').groupby('goal_id').last()
        sns.barplot(x=latest_sessions.index, y=latest_sessions['accuracy_percentage'], ax=ax3)
        ax3.set_title('Latest Session Performance')
        ax3.set_xlabel('Goal ID')
        ax3.set_ylabel('Accuracy (%)')
        ax3.axhline(y=80, color='r', linestyle='--', label='Typical Target')
        ax3.legend()
        
        plt.tight_layout()
        return plt.gcf()