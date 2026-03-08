import math

def calculate_probability(ability: float, difficulty: float) -> float:
    """
    Rasch Model: P(correct) = 1 / (1 + exp(-(theta - beta)))
    """
    return 1 / (1 + math.exp(-(ability - difficulty)))

def update_ability(current_ability: float, difficulty: float, is_correct: bool) -> float:
    """
    Simplified Bayesian update for 1D IRT.
    theta_new = theta_old + K * (result - P(correct))
    K is a sensitivity constant that decreases as more questions are answered.
    """
    prob = calculate_probability(current_ability, difficulty)
    actual = 1.0 if is_correct else 0.0
    
    # Sensitivity constant (K-factor similar to Elo or IRT step size)
    # We can refine this based on the number of questions answered if we pass the count
    k = 0.5 
    
    new_ability = current_ability + k * (actual - prob)
    
    # Constrain ability between 0.0 and 1.5 (extending a bit for granularity)
    return max(0.1, min(1.0, new_ability))

def get_next_question_difficulty(current_ability: float) -> float:
    """
    Target a question with difficulty closest to the user's current ability.
    """
    return current_ability
