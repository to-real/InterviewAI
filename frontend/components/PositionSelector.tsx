'use client';

import { ChevronDown, Briefcase, Target } from 'lucide-react';
import { useState } from 'react';
import type { TargetPosition } from '@/types';

interface Position {
  id: TargetPosition;
  title: string;
  description: string;
  level: string;
  keywords: string[];
}

interface PositionSelectorProps {
  value: TargetPosition;
  onChange: (position: TargetPosition) => void;
}

const positions: Position[] = [
  {
    id: 'ai_pm_junior',
    title: 'AI产品经理（初级）',
    description: '0-2年经验，专注于AI产品的基础功能设计和需求分析',
    level: '初级',
    keywords: ['需求分析', '功能设计', '基础AI知识'],
  },
  {
    id: 'ai_pm_mid',
    title: 'AI产品经理（中级）',
    description: '2-5年经验，负责独立AI产品线规划和项目管理',
    level: '中级',
    keywords: ['产品规划', '项目管理', '技术理解'],
  },
  {
    id: 'ai_pm_senior',
    title: 'AI产品经理（高级）',
    description: '5年以上经验，负责战略级AI产品规划和团队管理',
    level: '高级',
    keywords: ['战略规划', '团队管理', '商业洞察'],
  },
  {
    id: 'ai_pm_tech',
    title: 'AI技术产品经理',
    description: '专注于AI技术栈和平台型产品设计',
    level: '专业',
    keywords: ['技术背景', 'API设计', '系统思维'],
  },
  {
    id: 'ai_pm_data',
    title: 'AI数据产品经理',
    description: '专注于数据驱动的AI产品设计和数据策略',
    level: '专业',
    keywords: ['数据策略', '数据治理', '机器学习理解'],
  },
];

export function PositionSelector({ value, onChange }: PositionSelectorProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false);
  const selectedPosition = positions.find(pos => pos.id === value);

  const handleSelect = (position: Position) => {
    onChange(position.id);
    setIsOpen(false);
  };

  return (
    <div className="relative">
      {/* Select Button */}
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between p-3 border border-secondary-300 rounded-lg bg-white hover:border-secondary-400 transition-colors"
      >
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
            <Briefcase className="w-4 h-4 text-primary-600" />
          </div>
          <div className="text-left">
            <div className="font-medium text-secondary-900">
              {selectedPosition?.title}
            </div>
            <div className="text-sm text-secondary-500">
              {selectedPosition?.description}
            </div>
          </div>
        </div>

        <ChevronDown className={`w-5 h-5 text-secondary-400 transition-transform ${
          isOpen ? 'rotate-180' : ''
        }`} />
      </button>

      {/* Dropdown */}
      {isOpen && (
        <div className="absolute z-10 w-full mt-2 bg-white border border-secondary-200 rounded-lg shadow-lg">
          <div className="p-2">
            {positions.map((position) => (
              <button
                key={position.id}
                onClick={() => handleSelect(position)}
                className={`
                  w-full text-left p-3 rounded-lg transition-colors
                  ${position.id === value
                    ? 'bg-primary-50 border border-primary-200'
                    : 'hover:bg-secondary-50'
                  }
                `}
              >
                <div className="flex items-start space-x-3">
                  <div className={`
                    w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0
                    ${position.id === value
                      ? 'bg-primary-600'
                      : 'bg-secondary-100'
                    }
                  `}>
                    <Target className={`
                      w-4 h-4
                      ${position.id === value
                        ? 'text-white'
                        : 'text-secondary-600'
                      }
                    `} />
                  </div>

                  <div className="flex-1">
                    <div className="flex items-center space-x-2">
                      <h4 className={`font-medium ${
                        position.id === value
                          ? 'text-primary-900'
                          : 'text-secondary-900'
                      }`}>
                        {position.title}
                      </h4>
                      <span className={`
                        px-2 py-1 text-xs rounded-full
                        ${position.id === value
                          ? 'bg-primary-100 text-primary-800'
                          : 'bg-secondary-100 text-secondary-800'
                        }
                      `}>
                        {position.level}
                      </span>
                    </div>

                    <p className="text-sm text-secondary-600 mt-1">
                      {position.description}
                    </p>

                    <div className="flex flex-wrap gap-1 mt-2">
                      {position.keywords.map((keyword) => (
                        <span
                          key={keyword}
                          className={`
                            px-2 py-0.5 text-xs rounded
                            ${position.id === value
                              ? 'bg-primary-100 text-primary-700'
                              : 'bg-secondary-100 text-secondary-700'
                            }
                          `}
                        >
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-0"
          onClick={() => setIsOpen(false)}
        />
      )}
    </div>
  );
}