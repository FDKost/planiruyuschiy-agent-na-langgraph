# Планирующий агент на LangGraph

## Requirements
- [high] Определение состояния: Создать TypedDict PlanningState с полями task, plan, current_step, results.
- [high] Узел планирования: LLM разбивает задачу на 3–6 шагов, возвращает план в JSON, парсится в plan, устанавливается current_step=0 и results=[].
- [high] Узел выполнения: Выполняет один шаг plan[current_step], добавляет результат в results, увеличивает current_step.
- [high] Условие should_continue: Если current_step >= len(plan) – переход в finish, иначе – повторить execution.
- [high] Граф агента: START → planning → execution → should_continue (loop back to execution) → finish → END.
- [high] Демонстрация: Запустить агент с задачей «Сравни Python и JavaScript», вывести план, шаги и итоговый ответ в консоли.
