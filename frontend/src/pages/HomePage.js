import React from 'react';
import { Link } from 'react-router-dom';
import { DocumentTextIcon, ChatBubbleLeftRightIcon, CloudArrowUpIcon } from '@heroicons/react/24/outline';

function HomePage() {
  const features = [
    {
      name: 'Upload Documents',
      description: 'Upload PDF, DOCX, and TXT files for intelligent analysis',
      icon: CloudArrowUpIcon,
      link: '/documents',
    },
    {
      name: 'Smart Chat',
      description: 'Ask questions and get accurate answers from your documents',
      icon: ChatBubbleLeftRightIcon,
      link: '/chat',
    },
    {
      name: 'Document Management',
      description: 'View, manage, and delete your uploaded documents',
      icon: DocumentTextIcon,
      link: '/documents',
    },
  ];

  return (
    <div className="py-12">
      <div className="max-w-7xl mx-auto">
        <div className="text-center">
          <h1 className="text-4xl font-extrabold text-gray-900 sm:text-5xl sm:tracking-tight lg:text-6xl">
            Welcome to DocuChat Pro
          </h1>
          <p className="mt-5 max-w-xl mx-auto text-xl text-gray-500">
            Advanced RAG system powered by Azure OpenAI, LangChain, and LangGraph
          </p>
        </div>

        <div className="mt-16">
          <div className="grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((feature) => (
              <Link
                key={feature.name}
                to={feature.link}
                className="relative group bg-white p-6 rounded-lg shadow-sm hover:shadow-md transition-shadow"
              >
                <div>
                  <span className="rounded-lg inline-flex p-3 bg-indigo-50 text-indigo-700 ring-4 ring-white">
                    <feature.icon className="h-6 w-6" aria-hidden="true" />
                  </span>
                </div>
                <div className="mt-4">
                  <h3 className="text-lg font-medium text-gray-900">
                    {feature.name}
                  </h3>
                  <p className="mt-2 text-sm text-gray-500">
                    {feature.description}
                  </p>
                </div>
                <span className="absolute top-6 right-6 text-gray-300 group-hover:text-indigo-600 transition-colors">
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </span>
              </Link>
            ))}
          </div>
        </div>

        <div className="mt-16 bg-indigo-50 rounded-lg p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Features
          </h2>
          <ul className="space-y-3 text-gray-700">
            <li className="flex items-start">
              <svg className="h-6 w-6 text-indigo-600 mt-0.5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span>RAG (Retrieval-Augmented Generation) architecture</span>
            </li>
            <li className="flex items-start">
              <svg className="h-6 w-6 text-indigo-600 mt-0.5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span>Azure OpenAI integration with GPT-4</span>
            </li>
            <li className="flex items-start">
              <svg className="h-6 w-6 text-indigo-600 mt-0.5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span>ChromaDB vector database for semantic search</span>
            </li>
            <li className="flex items-start">
              <svg className="h-6 w-6 text-indigo-600 mt-0.5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span>LangChain and LangGraph for intelligent agents</span>
            </li>
            <li className="flex items-start">
              <svg className="h-6 w-6 text-indigo-600 mt-0.5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span>PostgreSQL for metadata and conversation history</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default HomePage;
