import os
import numpy as np
from scipy.stats import kruskal, rankdata
from scipy.stats import friedmanchisquare, rankdata
from scipy.stats import mannwhitneyu, rankdata
import scikit_posthocs as sp
from concurrent.futures import ThreadPoolExecutor

# Function to read data from a text file and return a specified column as a numpy array
def read_data(file_path, column_index):
    with open(file_path, 'r') as file:
        data = []
        for line in file:
            split_line = line.split()
            if len(split_line) > column_index:
                data.append(float(split_line[column_index]))
    return np.array(data)

# Function to process corresponding files from each folder for the Kruskal-Wallis test
def process_kruskal(file1, file2, file3, file4, column_index):
    group1 = read_data(file1, column_index)
    group2 = read_data(file2, column_index)
    group3 = read_data(file3, column_index)
    group4 = read_data(file4, column_index)
    
    # Ensure all groups have the same length
    min_length = min(len(group1), len(group2), len(group3), len(group4))
    group1 = group1[:min_length]
    group2 = group2[:min_length]
    group3 = group3[:min_length]
    group4 = group4[:min_length]

    # Combine all groups to rank the data
    combined_data = np.concatenate([group1, group2, group3, group4])
    ranks = rankdata(combined_data)  # Calculate ranks for all data

    # Split ranks back into the individual groups
    ranks_group1 = ranks[:len(group1)]
    ranks_group2 = ranks[len(group1):len(group1) + len(group2)]
    ranks_group3 = ranks[len(group1) + len(group2):len(group1) + len(group2) + len(group3)]
    ranks_group4 = ranks[len(group1) + len(group2) + len(group3):]

    # Perform Kruskal-Wallis test on the ranks
    stat, p_value = kruskal(ranks_group1, ranks_group2, ranks_group3, ranks_group4)
    
    # Perform Dunn's post-hoc test (pairwise comparisons) for every scenario
    dunn_results = sp.posthoc_dunn([ranks_group1, ranks_group2, ranks_group3, ranks_group4], p_adjust='bonferroni')
    
    # Compute mean ranks for each group
    mean_rank_group1 = np.mean(ranks_group1)
    mean_rank_group2 = np.mean(ranks_group2)
    mean_rank_group3 = np.mean(ranks_group3)
    mean_rank_group4 = np.mean(ranks_group4)
    
    return (file1, stat, p_value, mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4, dunn_results)


# Function to process corresponding files from each folder for the Friedman test
def process_friedman(file1, file2, file3, file4, column_index):
    group1 = read_data(file1, column_index)
    group2 = read_data(file2, column_index)
    group3 = read_data(file3, column_index)
    group4 = read_data(file4, column_index)
    
    # Ensure all groups have the same length
    min_length = min(len(group1), len(group2), len(group3), len(group4))
    group1 = group1[:min_length]
    group2 = group2[:min_length]
    group3 = group3[:min_length]
    group4 = group4[:min_length]

    # Perform Friedman test
    stat, p_value = friedmanchisquare(group1, group2, group3, group4)
    
    # Combine groups and rank them (row-wise ranking since it's repeated measures)
    data = np.array([group1, group2, group3, group4]).T  # Transpose so that samples are rows
    ranked_data = np.apply_along_axis(rankdata, 1, data)  # Rank each row
    
    # Calculate mean ranks for each group
    mean_rank_group1 = np.mean(ranked_data[:, 0])
    mean_rank_group2 = np.mean(ranked_data[:, 1])
    mean_rank_group3 = np.mean(ranked_data[:, 2])
    mean_rank_group4 = np.mean(ranked_data[:, 3])
    
    # Perform Nemenyi post-hoc test (pairwise comparisons)
    nemenyi_results = sp.posthoc_nemenyi_friedman(data)
    
    return (file1, stat, p_value, mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4, nemenyi_results)


def process_wilcoxon(file1, file2, file3, file4, column_index):
    group1 = read_data(file1, column_index)
    group2 = read_data(file2, column_index)
    group3 = read_data(file3, column_index)
    group4 = read_data(file4, column_index)
    
    # Ensure all groups have the same length
    min_length = min(len(group1), len(group2), len(group3), len(group4))
    group1 = group1[:min_length]
    group2 = group2[:min_length]
    group3 = group3[:min_length]
    group4 = group4[:min_length]

    # Combine all data to compute ranks
    combined_data = np.concatenate([group1, group2, group3, group4])
    ranks = rankdata(combined_data)  # Compute ranks for all data

    # Split ranks back into the individual groups
    ranks_group1 = ranks[:len(group1)]
    ranks_group2 = ranks[len(group1):len(group1) + len(group2)]
    ranks_group3 = ranks[len(group1) + len(group2):len(group1) + len(group2) + len(group3)]
    ranks_group4 = ranks[len(group1) + len(group2) + len(group3):]

    # Perform Wilcoxon rank-sum test for each pair using ranks
    stat_12, p_value_12 = mannwhitneyu(ranks_group1, ranks_group2)
    stat_13, p_value_13 = mannwhitneyu(ranks_group1, ranks_group3)
    stat_14, p_value_14 = mannwhitneyu(ranks_group1, ranks_group4)
    stat_23, p_value_23 = mannwhitneyu(ranks_group2, ranks_group3)
    stat_24, p_value_24 = mannwhitneyu(ranks_group2, ranks_group4)
    stat_34, p_value_34 = mannwhitneyu(ranks_group3, ranks_group4)
    
    return (file1, stat_12, p_value_12, stat_13, p_value_13, stat_14, p_value_14,
            stat_23, p_value_23, stat_24, p_value_24, stat_34, p_value_34,
            ranks_group1, ranks_group2, ranks_group3, ranks_group4)


# Paths to the folders
folder1 = 'C:/Users/chris/OneDrive/Υπολογιστής/peiramata1'
folder2 = 'C:/Users/chris/OneDrive/Υπολογιστής/peiramata2'
folder3 = 'C:/Users/chris/OneDrive/Υπολογιστής/peiramata3'
folder4 = 'C:/Users/chris/OneDrive/Υπολογιστής/peiramata4'

# Verify that the folders exist
for folder in [folder1, folder2, folder3, folder4]:
    if not os.path.exists(folder):
        raise FileNotFoundError(f"The folder {folder} does not exist. Please check the path.")

# Specify which column to use for the test (0 for the first column, 1 for the second column)
column_index = 1

# List files in each folder, filter by '_f' in the filename, and ensure they are sorted
files1 = sorted([f for f in os.listdir(folder1) if '_f' in f])
files2 = sorted([f for f in os.listdir(folder2) if '_f' in f])
files3 = sorted([f for f in os.listdir(folder3) if '_f' in f])
files4 = sorted([f for f in os.listdir(folder4) if '_f' in f])

# Ensure the number of files in each folder is the same
assert len(files1) == len(files2) == len(files3) == len(files4)

# Initialize variables
kruskal_stats = []
mean_ranks = []
dunn_results_all = []
wilcoxon_stats = []

# Initialize counters for wins, draws, and losses for each group for Kruskal-Wallis test
total_wins_kw = [0, 0, 0, 0]  # Wins for Group 1, 2, 3, 4
total_draws_kw = [0, 0, 0, 0]  # Draws for Group 1, 2, 3, 4
total_losses_kw = [0, 0, 0, 0]  # Losses for Group 1, 2, 3, 4

# Initialize counters for wins, draws, and losses for each group for Friedman test
total_wins_f = [0, 0, 0, 0]  # Wins for Group 1, 2, 3, 4
total_draws_f = [0, 0, 0, 0]  # Draws for Group 1, 2, 3, 4
total_losses_f = [0, 0, 0, 0]  # Losses for Group 1, 2, 3, 4

# Initialize counters for wins, draws, and losses for each group for wilcoxon test
total_wins_w = [0, 0, 0, 0]  # Wins for Group 1, 2, 3, 4
total_draws_w = [0, 0, 0, 0]  # Draws for Group 1, 2, 3, 4
total_losses_w = [0, 0, 0, 0]  # Losses for Group 1, 2, 3, 4

# Use ThreadPoolExecutor to process files in parallel
with ThreadPoolExecutor() as executor:
    
    print("Kruskal test printing")
    
    futures = []
    for i in range(len(files1)):
        file1 = os.path.join(folder1, files1[i])
        file2 = os.path.join(folder2, files2[i])
        file3 = os.path.join(folder3, files3[i])
        file4 = os.path.join(folder4, files4[i])
        futures.append(executor.submit(process_kruskal, file1, file2, file3, file4, column_index))

    for future in futures:
        file1, stat, p_value, mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4, dunn_results = future.result()
        print(f'File: {file1}')
        print(f'Kruskal-Wallis test statistic: {stat}')
        print(f'Kruskal-Wallis p-value: {p_value}')
        if p_value < 0.05:
            print('Reject the null hypothesis (Kruskal-Wallis): There is a significant difference between the groups.')
        else:
            print('Fail to reject the null hypothesis (Kruskal-Wallis): No significant difference between the groups.')
        print(f'Mean ranks: Group 1 = {mean_rank_group1}, Group 2 = {mean_rank_group2}, Group 3 = {mean_rank_group3}, Group 4 = {mean_rank_group4}')
        
        # Print Dunn's post-hoc analysis results
        print("Dunn's post-hoc analysis results (adjusted p-values):")
        print(dunn_results)
        
        kruskal_stats.append(stat)
        mean_ranks.append((mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4))
        dunn_results_all.append(dunn_results)

        # Initialize comparison between groups for the current scenario
        mean_ranks = [mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4]
        for i in range(4):
            for j in range(i + 1, 4):  # Only compare different groups
                p_val = dunn_results.iloc[i, j]  # Get p-value for group i vs group j
                mean_i = mean_ranks[i]
                mean_j = mean_ranks[j]
                
                if p_val > 0.05:
                    # If p-value > 0.05, it's a draw
                    total_draws_kw[i] += 1
                    total_draws_kw[j] += 1
                else:
                    # If p-value < 0.05, the group with the smaller mean rank wins
                    if mean_i < mean_j:
                        total_wins_kw[i] += 1
                        total_losses_kw[j] += 1
                    else:
                        total_wins_kw[j] += 1
                        total_losses_kw[i] += 1
                        
    print("*******************************************************************************")
    # Display total wins, draws, and losses for each group
    group_names = ['Group 1', 'Group 2', 'Group 3', 'Group 4']
    for i in range(4):
        print(f"{group_names[i]} - Wins: {total_wins_kw[i]}, Draws: {total_draws_kw[i]}, Losses: {total_losses_kw[i]}")

    # Determine the group with the most wins
    max_wins = max(total_wins_kw)
    winning_group_index = total_wins_kw.index(max_wins)
    print(f"The winning group is {group_names[winning_group_index]} with {max_wins} wins.")
    print("*******************************************************************************")
    

    print("Friedman test printing")

    futures = []
    for i in range(len(files1)):
        file1 = os.path.join(folder1, files1[i])
        file2 = os.path.join(folder2, files2[i])
        file3 = os.path.join(folder3, files3[i])
        file4 = os.path.join(folder4, files4[i])
        futures.append(executor.submit(process_friedman, file1, file2, file3, file4, column_index))

    for future in futures:
        file1, stat, p_value, mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4, nemenyi_results = future.result()
        print(f'File: {file1}')
        print(f'Friedman test statistic: {stat}')
        print(f'Friedman p-value: {p_value}')
        if p_value < 0.05:
            print('Reject the null hypothesis (Friedman): There is a significant difference between the groups.')
        else:
            print('Fail to reject the null hypothesis (Friedman): No significant difference between the groups.')
        print(f'Mean ranks: Group 1 = {mean_rank_group1}, Group 2 = {mean_rank_group2}, Group 3 = {mean_rank_group3}, Group 4 = {mean_rank_group4}')
        
        # Print Nemenyi's post-hoc analysis results
        print("Nemenyi's post-hoc analysis results (adjusted p-values):")
        print(nemenyi_results)

        # Initialize comparison between groups for the current scenario
        mean_ranks = [mean_rank_group1, mean_rank_group2, mean_rank_group3, mean_rank_group4]
        pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
        
        for (i, j) in pairs:
            p_val = nemenyi_results.iloc[i, j]  # Get p-value for group i vs group j
            mean_i = mean_ranks[i]
            mean_j = mean_ranks[j]
            
            if p_val > 0.05:
                # If p-value > 0.05, it's a draw
                total_draws_f[i] += 1
                total_draws_f[j] += 1
            else:
                # If p-value < 0.05, the group with the smaller mean rank wins
                if mean_i < mean_j:
                    total_wins_f[i] += 1
                    total_losses_f[j] += 1
                else:
                    total_wins_f[j] += 1
                    total_losses_f[i] += 1

    print("*******************************************************************************")
    # Display total wins, draws, and losses for each group
    group_names = ['Group 1', 'Group 2', 'Group 3', 'Group 4']
    for i in range(4):
        print(f"{group_names[i]} - Wins: {total_wins_f[i]}, Draws: {total_draws_f[i]}, Losses: {total_losses_f[i]}")

    # Determine the group with the most wins
    max_wins = max(total_wins_f)
    winning_group_index = total_wins_f.index(max_wins)
    print(f"The winning group is {group_names[winning_group_index]} with {max_wins} wins.")
    print("*******************************************************************************")
    
    
    print("Wilcoxon test printing")   
        
    futures = []
    for i in range(len(files1)):
        file1 = os.path.join(folder1, files1[i])
        file2 = os.path.join(folder2, files2[i])
        file3 = os.path.join(folder3, files3[i])
        file4 = os.path.join(folder4, files4[i])
        futures.append(executor.submit(process_wilcoxon, file1, file2, file3, file4, column_index))

    for future in futures:
        (file1, stat_12, p_value_12, stat_13, p_value_13, stat_14, p_value_14,
         stat_23, p_value_23, stat_24, p_value_24, stat_34, p_value_34,
         ranks_group1, ranks_group2, ranks_group3, ranks_group4) = future.result()
        
        wilcoxon_stats.append((stat_12, p_value_12, stat_13, p_value_13, stat_14, p_value_14,
                               stat_23, p_value_23, stat_24, p_value_24, stat_34, p_value_34))
        
        print(f'File: {file1}')
        
        print(f'Wilcoxon test (Group 1 vs Group 2): test statistic = {stat_12}, p-value = {p_value_12}')
        print(f'Wilcoxon test (Group 1 vs Group 3): test statistic = {stat_13}, p-value = {p_value_13}')
        print(f'Wilcoxon test (Group 1 vs Group 4): test statistic = {stat_14}, p-value = {p_value_14}')
        print(f'Wilcoxon test (Group 2 vs Group 3): test statistic = {stat_23}, p-value = {p_value_23}')
        print(f'Wilcoxon test (Group 2 vs Group 4): test statistic = {stat_24}, p-value = {p_value_24}')
        print(f'Wilcoxon test (Group 3 vs Group 4): test statistic = {stat_34}, p-value = {p_value_34}')
            
       # Compare each pair of groups and update wins, draws, and losses
        comparisons = [
            (p_value_12, ranks_group1, ranks_group2, 0, 1),
            (p_value_13, ranks_group1, ranks_group3, 0, 2),
            (p_value_14, ranks_group1, ranks_group4, 0, 3),
            (p_value_23, ranks_group2, ranks_group3, 1, 2),
            (p_value_24, ranks_group2, ranks_group4, 1, 3),
            (p_value_34, ranks_group3, ranks_group4, 2, 3)
        ]

        for p_val, ranks_i, ranks_j, i, j in comparisons:
            if p_val > 0.05:
                # Draw
                total_draws_w[i] += 1
                total_draws_w[j] += 1
            else:
                # Determine win/loss based on the rank sums
                if np.sum(ranks_i) < np.sum(ranks_j):
                    total_wins_w[i] += 1
                    total_losses_w[j] += 1
                else:
                    total_wins_w[j] += 1
                    total_losses_w[i] += 1 

    print("*******************************************************************************")
    # Display total wins, draws, and losses for each group
    group_names = ['Group 1', 'Group 2', 'Group 3', 'Group 4']
    for i in range(4):
        print(f"{group_names[i]} - Wins: {total_wins_w[i]}, Draws: {total_draws_w[i]}, Losses: {total_losses_w[i]}")

    # Determine the group with the most wins
    max_wins = max(total_wins_w)
    winning_group_index = total_wins_w.index(max_wins)
    print(f"The winning group is {group_names[winning_group_index]} with {max_wins} wins.")
    print("*******************************************************************************")