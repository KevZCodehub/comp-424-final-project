"""Student agent: edit ONLY this file."""
from agents.agent import Agent
from store import register_agent
from helpers import (Move, get_valid_moves, execute_move, check_winner,
                     check_endgame, random_move, copy_state, top_view, LINES)
from constants import *
import numpy as np
import time

@register_agent("student_agent")          # do not change this string
class StudentAgent(Agent):
    def __init__(self):
        """Set up your agent. This runs once per game, before the first move, and must finish
        within INIT_TIME_LIMIT seconds."""
        super().__init__()
        self.name = "StudentAgent"
        self.lines = None # all possible winning lines
        self.turns = 0

    def step(self, board, reserves, player, opponent):
        """Return the Move you want to play.

        Takes: board, reserves - your own copies of the current position.
               player, opponent - your player number (1 or 2) and the other one.
        Agent.step in agents/agent.py explains each argument and the time limit.
        """
        start = time.perf_counter()
        margin = 0.3
        ply = 2 * self.turns + player - 1
        self.turns += 1

        # setting up all possible winninglines on the first step and passes on following steps
        if self.lines is None:
            self.lines = []
            for line in LINES[WIN_LENGTH]:
                blocked = False
                for cell in line:
                    row = cell[0]
                    column = cell[1]
                    if board[row, column, SMALL] == OBSTACLE:
                        blocked = True
                if blocked == False:
                    self.lines.append(line)

        # ALLOW_MOVES and WIN_LENGTH (from constants) are the rule flags of this game.
        # helpers.get_valid_moves / check_winner already respect them; your own
        # move generator and evaluation function must too.
        # TODO: replace with your search. Keep (time.perf_counter() - start) < STEP_TIME_LIMIT - margin.

        
        moves = get_valid_moves(board, reserves, player)
        best_move = moves[0]
        best_score = -1000000
        alpha = -1000000
        beta = 1000000
        
        # checking if a next possible move can end the game greedy style and score all possible moves
        for move in moves:
            # stop and just give best possible move at time limit
            if time.perf_counter() - start >= STEP_TIME_LIMIT - margin:
                break

            new_board, new_reserves = copy_state(board, reserves)
            execute_move(new_board, new_reserves, player, move)
            score, complete = _alpha_beta(
                new_board, new_reserves, opponent, player, opponent,
                self.lines, 2, alpha, beta, ply + 1, start, margin)

            if complete == False:
                break

            if score == 100000:
                return move

            if score > best_score:
                best_score = score
                best_move = move

            if score > alpha:
                alpha = score

        return best_move

# score a possible board after our move as h 
def _evaluate(board, reserves, lines, player, opponent):
    owners, sizes = top_view(board)
    weights = [0, 1, 10, 100, 100000]
    total = 0

    for line in lines:
        player_count = 0
        opponent_count = 0

        for cell in line:
            row = cell[0]
            column = cell[1]

            if owners[row, column] == player:
                player_count += 1
            if owners[row, column] == opponent:
                opponent_count += 1

        if opponent_count == 0:
            total += weights[player_count]
            for cell in line:
                row = cell[0]
                column = cell[1]

                if owners[row, column] == player:
                    if sizes[row, column] == LARGE:
                        total += 5
                    elif sizes[row, column] == MEDIUM:
                        total += 2
                        if reserves[opponent, LARGE] == 0:
                            total += 3
                    elif sizes[row, column] == SMALL:
                        if reserves[opponent, MEDIUM] == 0 and reserves[opponent, LARGE] == 0:
                            total += 3

        if player_count == 0:
            total -= weights[opponent_count]
            for cell in line:
                row = cell[0]
                column = cell[1]

                if owners[row, column] == opponent:
                    if sizes[row, column] == LARGE:
                        total -= 5
                    elif sizes[row, column] == MEDIUM:
                        total -= 2
                        if reserves[player, LARGE] == 0:
                            total -= 3
                    elif sizes[row, column] == SMALL:
                        if reserves[player, MEDIUM] == 0 and reserves[player, LARGE] == 0:
                            total -= 3

    return total

# looks at possible future board and returns best move
def _alpha_beta(board, reserves, turn, player, opponent, lines,
                depth, alpha, beta, ply, start, margin):
    if time.perf_counter() - start >= STEP_TIME_LIMIT - margin:
        return 0, False

    over, winner, reason = check_endgame(board, reserves, turn, ply)

    if over:
        if winner == player:
            return 100000, True
        if winner == opponent:
            return -100000, True
        return 0, True

    if depth == 0:
        return _evaluate(board, reserves, lines, player, opponent), True

    moves = get_valid_moves(board, reserves, turn)

    if turn == player:
        best_score = float('-inf')

        for move in moves:
            new_board, new_reserves = copy_state(board, reserves)
            execute_move(new_board, new_reserves, turn, move)
            score, complete = _alpha_beta(
                new_board, new_reserves, opponent, player, opponent,
                lines, depth - 1, alpha, beta, ply + 1, start, margin)

            if complete == False:
                return 0, False

            if score > best_score:
                best_score = score

            if score > alpha:
                alpha = score

            if alpha >= beta:
                break

        return best_score, True

    best_score = 1000000

    for move in moves:
        new_board, new_reserves = copy_state(board, reserves)
        execute_move(new_board, new_reserves, turn, move)
        score, complete = _alpha_beta(
            new_board, new_reserves, player, player, opponent,
            lines, depth - 1, alpha, beta, ply + 1, start, margin)

        if complete == False:
            return 0, False

        if score < best_score:
            best_score = score

        if score < beta:
            beta = score

        if alpha >= beta:
            break

    return best_score, True
