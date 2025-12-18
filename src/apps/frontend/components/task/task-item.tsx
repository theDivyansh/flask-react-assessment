import React from 'react';
import { Task } from '../../types/task';

interface TaskItemProps {
  task: Task;
  onEdit: () => void;
  onDelete: () => void;
}

const TaskItem: React.FC<TaskItemProps> = ({ task, onEdit, onDelete }) => {
  const createdDate = new Date(task.created_at).toLocaleDateString();
  const updatedDate = new Date(task.updated_at).toLocaleDateString();

  return (
    <div className="rounded-sm border border-stroke bg-gray-50 p-4 dark:border-strokedark dark:bg-boxdark-2 hover:bg-gray-100 dark:hover:bg-boxdark transition">
      <div className="flex items-start justify-between gap-4">
        {/* Task Content */}
        <div className="flex-1 min-w-0">
          <h4 className="font-semibold text-black dark:text-white truncate">
            {task.title}
          </h4>
          {task.description && (
            <p className="text-sm text-bodydark mt-1 line-clamp-2">
              {task.description}
            </p>
          )}
          <div className="flex gap-4 mt-3 text-xs text-bodydark">
            <span>Created: {createdDate}</span>
            <span>Updated: {updatedDate}</span>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-2 flex-shrink-0">
          <button
            onClick={onEdit}
            className="inline-flex items-center justify-center rounded bg-primary bg-opacity-10 py-2 px-4 text-center font-medium text-primary hover:bg-opacity-20 transition"
            title="Edit task"
          >
            Edit
          </button>
          <button
            onClick={onDelete}
            className="inline-flex items-center justify-center rounded bg-danger bg-opacity-10 py-2 px-4 text-center font-medium text-danger hover:bg-opacity-20 transition"
            title="Delete task"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  );
};

export default TaskItem;
