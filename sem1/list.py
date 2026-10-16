def count_vowels(new_word: str) -> list:
    """
    Parameters
    ----------
        new_word : str - Слово для подсчета гласных

    Returns
    -------
        list: Список из найденных гласных

    Функция для нахождения гласных в слове.
    """

    vowels = ['a', 'i', 'u', 'o', 'e']
    found = []
    for letter in new_word:
        if letter in vowels:
            if letter not in found:
                found.append(letter)
    return found


if __name__ == "__main__":
    my_word = "Artemov Egor Sergeevich"
    my_set = count_vowels(my_word)
    print(my_set)
