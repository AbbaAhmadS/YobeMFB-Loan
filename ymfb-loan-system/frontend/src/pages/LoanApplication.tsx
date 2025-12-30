import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../lib/api';
import { toast } from 'sonner';
import { ApplicationType, LoanPurpose, AccountType } from '../types';

export default function LoanApplicationPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    application_type: ApplicationType.INTERNAL,
    name: '',
    bvn: '',
    nin: '',
    phone: '',
    address: '',
    amount: '',
    period: '',
    purpose: LoanPurpose.BUSINESS,
    ministry: '',
    employee_id: '',
    ymfb_account_number: '',
    other_bank_account: '',
    account_type: AccountType.SAVINGS,
    accepted_terms: false,
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await api.post('/loan-applications', {
        ...formData,
        amount: parseFloat(formData.amount),
        period: parseInt(formData.period),
      });

      toast.success('Application created successfully');
      navigate('/dashboard');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to create application');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-white shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Loan Application</h2>
            
            <form onSubmit={handleSubmit}>
              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700">
                    Application Type
                  </label>
                  <select
                    className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                    value={formData.application_type}
                    onChange={(e) => setFormData({ ...formData, application_type: e.target.value as ApplicationType })}
                  >
                    <option value={ApplicationType.INTERNAL}>Internal</option>
                    <option value={ApplicationType.EXTERNAL}>External</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">
                    Full Name *
                  </label>
                  <input
                    type="text"
                    required
                    className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      BVN *
                    </label>
                    <input
                      type="text"
                      required
                      className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                      value={formData.bvn}
                      onChange={(e) => setFormData({ ...formData, bvn: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      NIN *
                    </label>
                    <input
                      type="text"
                      required
                      className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                      value={formData.nin}
                      onChange={(e) => setFormData({ ...formData, nin: e.target.value })}
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">
                    Phone *
                  </label>
                  <input
                    type="tel"
                    required
                    className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                    value={formData.phone}
                    onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">
                    Address *
                  </label>
                  <textarea
                    required
                    rows={3}
                    className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                    value={formData.address}
                    onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Loan Amount (₦) *
                    </label>
                    <input
                      type="number"
                      required
                      min="1000"
                      className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                      value={formData.amount}
                      onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">
                      Period (months) *
                    </label>
                    <input
                      type="number"
                      required
                      min="1"
                      className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                      value={formData.period}
                      onChange={(e) => setFormData({ ...formData, period: e.target.value })}
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">
                    Loan Purpose *
                  </label>
                  <select
                    className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
                    value={formData.purpose}
                    onChange={(e) => setFormData({ ...formData, purpose: e.target.value as LoanPurpose })}
                  >
                    <option value={LoanPurpose.BUSINESS}>Business</option>
                    <option value={LoanPurpose.PERSONAL}>Personal</option>
                    <option value={LoanPurpose.EDUCATION}>Education</option>
                    <option value={LoanPurpose.MEDICAL}>Medical</option>
                    <option value={LoanPurpose.OTHER}>Other</option>
                  </select>
                </div>

                <div className="flex items-center">
                  <input
                    type="checkbox"
                    required
                    className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    checked={formData.accepted_terms}
                    onChange={(e) => setFormData({ ...formData, accepted_terms: e.target.checked })}
                  />
                  <label className="ml-2 block text-sm text-gray-900">
                    I accept the terms and conditions *
                  </label>
                </div>

                <div className="flex justify-end space-x-4">
                  <button
                    type="button"
                    onClick={() => navigate('/dashboard')}
                    className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={loading}
                    className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:opacity-50"
                  >
                    {loading ? 'Submitting...' : 'Submit Application'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}

