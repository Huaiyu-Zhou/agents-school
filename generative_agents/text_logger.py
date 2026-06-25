import logging
import sys
from datetime import datetime

class TextSimulationLogger:
    def __init__(self, name="school_sim", log_file=None, level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Console handler with custom format
        console_format = logging.Formatter(
            '[%(asctime)s] [%(agent)s] [%(action)s]: %(message)s',
            datefmt='%H:%M'
        )
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler if specified
        if log_file:
            file_format = logging.Formatter(
                '%(asctime)s | %(agent)s | %(action)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
    
    def log_event(self, agent, action, message, **kwargs):
        extra = {'agent': agent, 'action': action}
        self.logger.info(message, extra=extra, **kwargs)
    
    def log_movement(self, agent, from_loc, to_loc):
        self.log_event(agent, 'MOVE', f'{from_loc} → {to_loc}')
    
    def log_conversation_start(self, agent1, agent2, location):
        self.log_event(agent1, 'CONVERSE', f'与 {agent2} 在 {location} 开始对话')
    
    def log_conversation_line(self, agent, line):
        self.log_event(agent, 'SAY', f'"{line}"')
    
    def log_thought(self, agent, thought):
        self.log_event(agent, 'THINK', thought)
    
    def log_schedule(self, agent, activity, time):
        self.log_event(agent, 'SCHEDULE', f'{time}: {activity}')

logger = TextSimulationLogger()

def log_agent_step(agent_name, step_data):
    if 'plan' in step_data:
        plan = step_data['plan']
        if 'action' in plan:
            action = plan['action']
            if action == 'move':
                logger.log_movement(agent_name, plan.get('from', '?'), plan.get('to', '?'))
            elif action == 'converse':
                logger.log_conversation_start(agent_name, plan.get('with', '?'), plan.get('location', '?'))
            elif action == 'think':
                logger.log_thought(agent_name, plan.get('thought', '思考中...'))
