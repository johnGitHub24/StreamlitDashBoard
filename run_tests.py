"""
執行所有測試
"""
import unittest
import sys
from pathlib import Path

# 加入專案路徑
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == '__main__':
    # 發現並執行所有測試
    loader = unittest.TestLoader()
    suite = loader.discover('tests', pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 輸出結果
    print(f"\n{'='*50}")
    print(f"測試執行完成")
    print(f"執行測試: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失敗: {len(result.failures)}")
    print(f"錯誤: {len(result.errors)}")
    print(f"{'='*50}")
    
    sys.exit(0 if result.wasSuccessful() else 1)





















